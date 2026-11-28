"""Tests for the training-job bench.

Run with:  python -m unittest discover -s training_bench/tests -v
"""

from __future__ import annotations

import io
import json
import unittest

from training_bench.bench.attribution import analyze
from training_bench.bench.prefetch import run_prefetch_sweep, classify_round_eras, mean
from training_bench.bench.runner import run_scenario
from training_bench.bench.scenarios import (healthy, three_kinds, with_silence,
                                            clock_stress, prefetch_reality)
from training_bench.sim.clock import deterministic_offset
from training_bench.sim.eventlog import read_events
from training_bench.sim.scenario import Scenario
from training_bench.sim.simulator import Simulator
from training_bench.sim.trace import trace_from_events


def _analyse(scenario):
    return run_scenario(scenario)


def _truth_verdict(sc, rnd):
    """The verdict a perfect analyser should reach, from injected facts.

    Ground truth for tests only; the analyser never sees this.
    """
    if rnd is None:
        return {r: _truth_verdict(sc, r) for r in range(sc.rounds)}
    for span in sc.silent.values():
        if span and span[0] <= rnd <= span[1]:
            return "barrier"
    for span in sc.probe_only.values():
        if span and span[0] <= rnd <= span[1]:
            return "barrier"
    for p in sc.slow:
        if p.active(rnd) and (p.rounds is None or rnd in p.rounds):
            return {"fetch": "data_path", "compute": "compute",
                    "comm": "comm", "mixed": "mixed"}[p.kind]
    return "unknown"


class ClockModelTests(unittest.TestCase):
    def test_offsets_are_deterministic_and_both_signed(self):
        ids = [f"w{i:02d}" for i in range(8)]
        offs = [deterministic_offset(w) for w in ids]
        self.assertEqual(offs, [deterministic_offset(w) for w in ids])
        self.assertTrue(any(o > 0 for o in offs))
        self.assertTrue(any(o < 0 for o in offs))

    def test_estimator_recovers_injected_offset(self):
        sc = clock_stress()
        res = _analyse(sc)
        for w in sc.worker_ids():
            est = res.analysis.offsets[w]
            truth = deterministic_offset(w, spread_ms=sc.clock_spread_ms)
            # Probe jitter sigma is 1.5 ms; the median over 16 samples should
            # be much closer than that to the injected offset.
            self.assertLess(abs(est.offset_ms - truth), 5.0,
                            f"{w}: est {est.offset_ms} vs truth {truth}")
            self.assertGreater(est.error_ms, 0.0)

    def test_no_probes_means_no_offset(self):
        sc = Scenario(workers=3, rounds=4, seed=1)
        sc.silent = {w: None for w in sc.worker_ids()}
        res = _analyse(sc)
        for w in sc.worker_ids():
            self.assertIsNone(res.analysis.offsets.get(w))

    def test_unaligned_worker_is_not_given_durations(self):
        sc = Scenario(workers=3, rounds=4, seed=2)
        ok = sc.worker_ids()[0]
        sc.silent = {w: None for w in sc.worker_ids() if w != ok}
        res = _analyse(sc)
        for w in sc.worker_ids():
            if w == ok:
                continue
            for ra in res.analysis.rounds:
                self.assertFalse(ra.workers[w].aligned)
                self.assertIsNone(ra.workers[w].fetch_ms)
                self.assertIsNone(ra.workers[w].compute_ms)

    def test_too_few_probes_is_refused(self):
        """Below MIN_SAMPLES probes, the estimator returns an unusable result."""
        from training_bench.bench.clockest import estimate_offset, MIN_SAMPLES
        sc = Scenario(workers=3, rounds=MIN_SAMPLES, seed=9)
        # Silence (not probe-only) suppresses probes.  Only the final round
        # reports, so each worker contributes a single probe sample.
        sc.silent = {w: (0, MIN_SAMPLES - 2) for w in sc.worker_ids()}
        res = _analyse(sc)
        for w in sc.worker_ids():
            est = res.analysis.offsets.get(w)
            self.assertIsNotNone(est)
            self.assertEqual(est.samples, 1)
            self.assertFalse(est.is_usable())


class TraceTests(unittest.TestCase):
    def test_log_roundtrips(self):
        sc = three_kinds()
        res = _analyse(sc)
        trace = res.analysis.trace
        self.assertEqual(trace.workers, sc.worker_ids())
        self.assertEqual(trace.bad_lines, 0)
        self.assertIsNotNone(trace.footer)

    def test_coordinator_is_not_a_worker(self):
        res = _analyse(healthy())
        self.assertNotIn("__coord__", res.analysis.trace.workers)

    def test_bad_lines_are_counted_not_fatal(self):
        sc = healthy()
        buf = io.StringIO()
        Simulator(sc, out=buf).run()
        lines = buf.getvalue().splitlines() + ["this is not json",
                                               json.dumps({"worker": "w00"})]
        trace = trace_from_events(read_events(iter(lines)), run_id="x",
                                  workers=sc.worker_ids(), rounds=sc.rounds)
        self.assertGreaterEqual(trace.bad_lines, 2)


class AttributionTests(unittest.TestCase):
    """The core claims: correct causes with evidence, and 'unknown' otherwise."""

    def test_three_kinds_are_recovered_exactly(self):
        sc = three_kinds()
        res = _analyse(sc)
        for ra in res.analysis.rounds:
            self.assertEqual(ra.verdict.verdict, _truth_verdict(sc, ra.round),
                             f"round {ra.round}")

    def test_every_attribution_cites_evidence(self):
        res = _analyse(three_kinds())
        for ra in res.analysis.rounds:
            if ra.verdict.confidence == "evidence-backed":
                self.assertTrue(ra.verdict.evidence)

    def test_healthy_run_has_no_false_attributions(self):
        res = _analyse(healthy())
        a = res.analysis
        self.assertEqual(a.confidence_counts().get("evidence-backed", 0), 0)
        self.assertEqual(set(a.verdict_counts()), {"unknown"})

    def test_silent_rounds_become_barrier_not_compute(self):
        sc = with_silence()
        res = _analyse(sc)
        a = res.analysis
        spans = [("silent", sc.silent), ("probe-only", sc.probe_only)]
        for label, mapping in spans:
            for wid, span in mapping.items():
                for r in range(span[0], span[1] + 1):
                    ra = a.rounds[r]
                    self.assertEqual(ra.verdict.verdict, "barrier", label)
                    self.assertEqual(ra.verdict.confidence, "weak", label)

    def test_silent_rounds_list_the_unknown(self):
        sc = with_silence()
        res = _analyse(sc)
        span = sc.silent["w03"]
        for r in range(span[0], span[1] + 1):
            joined = " ".join(res.analysis.rounds[r].verdict.unknowns)
            self.assertIn("w03", joined)
            self.assertIn("unmeasured", joined)

    def test_clock_stress_precision(self):
        """Under ±1.5 s offsets, no evidence-backed verdict may be wrong."""
        sc = clock_stress()
        res = _analyse(sc)
        truth = _truth_verdict(sc, None)
        for ra in res.analysis.rounds:
            v = ra.verdict
            if v.confidence != "evidence-backed":
                continue
            self.assertEqual(v.verdict, truth[ra.round],
                             f"round {ra.round}: claimed {v.verdict}, truth "
                             f"{truth[ra.round]}")

    def test_partial_prefetch_memory_is_visible(self):
        sc = prefetch_reality()
        sc.prefetch_depth = 2
        res = _analyse(sc)
        self.assertGreater(res.analysis.verdict_counts().get("compute", 0), 0)
        self.assertGreater(res.analysis.verdict_counts().get("barrier", 0), 0)

    def test_attribution_needs_no_ground_truth(self):
        """The analyser must run on the JSONL alone.

        Rebuild the trace in a fresh process-like path: parse the log, throw
        away the simulator summary, and analyse.  The verdicts must match.
        """
        sc = three_kinds()
        res = _analyse(sc)
        buf = io.StringIO()
        Simulator(sc, out=buf).run()
        buf.seek(0)
        tr = trace_from_events(read_events(buf), run_id="x",
                               workers=sc.worker_ids(), rounds=sc.rounds)
        a2 = analyze(tr)
        self.assertEqual(a2.verdict_counts(), res.analysis.verdict_counts())


class PrefetchTests(unittest.TestCase):
    def test_prefetch_helps_some_rounds(self):
        exp = run_prefetch_sweep(prefetch_reality, depths=[0, 2])
        self.assertLess(exp.results[-1].elapsed_ms, exp.results[0].elapsed_ms)

    def test_prefetch_does_not_help_compute_rounds(self):
        """Prefetch leaves the compute excess itself unchanged.

        Strong form: the true compute cost of the injected compute straggler
        is identical at depth 0 and at depth 2 -- prefetch cannot move math
        off the critical path -- and the analyser keeps naming compute.
        """
        sc = prefetch_reality()
        cls = classify_round_eras(sc)
        cost = {}
        for depth in (0, 2):
            s = prefetch_reality()
            s.prefetch_depth = depth
            r = Simulator(s).run()
            cost[depth] = mean([r["rounds"][i]["stages_true"]["w02"]["compute"]
                                for i in cls["compute_fault"]])
        self.assertAlmostEqual(cost[0], cost[2], delta=1.0,
                               msg=f"compute stage changed: {cost}")
        exp = run_prefetch_sweep(prefetch_reality, depths=[0, 2])
        self.assertGreater(exp.results[1].verdicts.get("compute", 0), 0)

    def test_prefetch_does_not_fix_silent_rounds(self):
        exp = run_prefetch_sweep(prefetch_reality, depths=[0, 2])
        cls = classify_round_eras(prefetch_reality())
        s0 = mean([exp.results[0].round_durations[i] for i in cls["silent"]])
        s2 = mean([exp.results[1].round_durations[i] for i in cls["silent"]])
        # Silent rounds are paced by the coordinator timeout, not data loading.
        self.assertGreater(s2, 300.0)
        self.assertGreater(s2 / s0, 0.6)

    def test_prefetch_saturates_on_data_rounds(self):
        """A deeper window hides short stalls and caps out; long ones persist.

        The look-ahead can absorb at most `window` ms per round.  So a deep
        prefetch drives the short early stalls down to the healthy baseline,
        while the longest stalls stay well above it -- the residual is exactly
        the part of the stall that exceeded the window.
        """
        sc = prefetch_reality()
        cls = classify_round_eras(sc)
        early = [i for i in cls["fetch_fault"] if i < 3]
        late = [i for i in cls["fetch_fault"] if i >= 6]
        exp = run_prefetch_sweep(prefetch_reality, depths=[0, 3])
        deep = exp.results[1].round_durations

        e0 = mean([exp.results[0].round_durations[i] for i in early])
        e3 = mean([deep[i] for i in early])
        l0 = mean([exp.results[0].round_durations[i] for i in late])
        l3 = mean([deep[i] for i in late])

        self.assertGreater(e0 - e3, 50.0)                  # short stalls hidden
        # A stall larger than the window is reduced by exactly one window
        # (3 * base_compute = 450 ms): the look-ahead can never absorb more.
        self.assertAlmostEqual(l0 - l3, 3.0 * sc.base_compute_ms, delta=5.0)
        # The long stalls remain clearly slower than the hidden ones: prefetch
        # did not fix them, it merely paid a fixed tax off the top.
        self.assertGreater(l3, e3 + 150.0)


class RealProcessTests(unittest.TestCase):
    """The multiprocess runner: real forks, real barrier, one log."""

    def test_real_run_produces_a_usable_log(self):
        from training_bench.sim.realsim import RealRun
        from training_bench.sim.scenario import SlowProfile
        sc = Scenario(workers=4, rounds=4, seed=3, base_fetch_ms=20,
                      base_compute_ms=40, round_timeout_ms=2000,
                      slow=[SlowProfile(worker="w01", kind="compute",
                                        magnitude_ms=120)])
        buf = io.StringIO()
        summary = RealRun(sc, out=buf).run()
        self.assertTrue(summary["real_processes"])
        buf.seek(0)
        tr = trace_from_events(read_events(buf), run_id="real",
                               workers=sc.worker_ids(), rounds=sc.rounds)
        self.assertEqual(tr.bad_lines, 0)
        self.assertEqual(tr.workers, sc.worker_ids())
        a = analyze(tr)
        counts = a.verdict_counts()
        self.assertGreater(counts.get("unknown", 0) + counts.get("compute", 0), 0)


class ReportTests(unittest.TestCase):
    def test_report_renders(self):
        from training_bench.bench.report import render_run, render_prefetch
        text = render_run(_analyse(three_kinds()))
        self.assertIn("## Rounds", text)
        self.assertIn("## Oracle cross-check", text)
        self.assertIn("## Clock alignment", text)

        exp = run_prefetch_sweep(prefetch_reality, depths=[0, 1, 2])
        ptxt = render_prefetch(exp, prefetch_reality())
        self.assertIn("## The counter-example", ptxt)
        self.assertIn("## What the analyser still says", ptxt)


if __name__ == "__main__":
    unittest.main()
