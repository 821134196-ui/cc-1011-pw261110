"""The prefetch counter-example: prove that read-ahead does not fix every slow round.

The claim under test
--------------------
"Just add prefetch" compresses the data stage, so the story goes, every slow
round must get faster.  This experiment shows the opposite with numbers from
the same simulator, not an opinion.

Method
------
For one fixed fault mix (a short data-path stall, a compute straggler, and a
silent node) we sweep `prefetch_depth` and measure:

  * total elapsed time,
  * the fraction of rounds still attributable to `compute` or `comm`/barrier,
  * the elapsed time of the rounds where each cause is active, so we can see
    where the win saturates.

The honest conclusion is not "prefetch is useless" -- it is "prefetch has a
domain, and the evidence shows the domain edge".  The report prints which
rounds got faster, which did not, and which the log cannot judge because the
worker was silent.
"""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..sim.eventlog import read_events
from ..sim.scenario import Scenario
from ..sim.simulator import Simulator
from ..sim.trace import trace_from_events
from .attribution import TraceAnalysis, analyze


@dataclass
class DepthResult:
    prefetch_depth: int
    elapsed_ms: float
    verdicts: Dict[str, int]
    round_durations: Dict[int, float]           # round -> release - round_start
    per_round_verdict: Dict[int, str]
    unknown_rounds: List[int]
    aligned_workers: Dict[str, int]             # worker -> aligned rounds


@dataclass
class PrefetchExperiment:
    scenario_factory: str
    depths: List[int]
    results: List[DepthResult] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "scenario": self.scenario_factory,
            "depths": self.depths,
            "results": [
                {
                    "prefetch_depth": r.prefetch_depth,
                    "elapsed_ms": round(r.elapsed_ms, 2),
                    "verdicts": r.verdicts,
                    "unknown_rounds": r.unknown_rounds,
                    "round_durations_ms": {k: round(v, 1)
                                           for k, v in r.round_durations.items()},
                }
                for r in self.results
            ],
        }


def _run_depth(scenario: Scenario, depth: int) -> DepthResult:
    scenario.prefetch_depth = depth
    buf = io.StringIO()
    summary = Simulator(scenario, out=buf).run()
    buf.seek(0)
    trace = trace_from_events(read_events(buf), run_id=f"pf{depth}",
                              workers=scenario.worker_ids(), rounds=scenario.rounds)
    a = analyze(trace)
    durations = {}
    verdicts_by_round = {}
    for ra in a.rounds:
        w = ra.window
        durations[ra.round] = w["duration_ms"] if w else float("nan")
        verdicts_by_round[ra.round] = ra.verdict.verdict
    aligned = {w: sum(1 for ra in a.rounds
                      if w in ra.workers and ra.workers[w].aligned)
               for w in trace.workers}
    return DepthResult(
        prefetch_depth=depth,
        elapsed_ms=summary["elapsed_true_ms"],
        verdicts=a.verdict_counts(),
        round_durations=durations,
        per_round_verdict=verdicts_by_round,
        unknown_rounds=a.unknown_rounds(),
        aligned_workers=aligned,
    )


def run_prefetch_sweep(scenario_factory, *, depths: Optional[List[int]] = None) -> PrefetchExperiment:
    """Run the same scenario at several prefetch depths.

    `scenario_factory` is a zero-argument callable returning a fresh Scenario;
    each depth needs its own copy because the simulator mutates the scenario.
    """
    depths = depths if depths is not None else [0, 1, 2, 3]
    exp = PrefetchExperiment(scenario_factory=scenario_factory.__name__,
                             depths=depths)
    for d in depths:
        exp.results.append(_run_depth(scenario_factory(), d))
    return exp


def classify_round_eras(scenario: Scenario) -> dict:
    """Split rounds into cause eras using the scenario's *true* fault windows.

    Ground truth is used here only to group rounds for a before/after
    comparison -- never to feed the analyser.  A profile with `rounds=None`
    is active every round and so cannot delimit an era; it is reported in
    `unbounded` so the caller can see the grouping is unavailable rather than
    silently mislabel it.
    """
    eras: dict = {"fetch_fault": [], "compute_fault": [], "comm_fault": [],
                  "silent": [], "probe_only": [], "unbounded": []}
    for p in scenario.slow:
        key = {"fetch": "fetch_fault", "compute": "compute_fault",
               "comm": "comm_fault", "mixed": "comm_fault"}.get(p.kind)
        if key is None:
            continue
        if p.rounds is None:
            eras["unbounded"].append({"worker": p.worker, "kind": p.kind,
                                      "magnitude_ms": p.magnitude_ms})
            continue
        for r in p.rounds:
            if 0 <= r < scenario.rounds:
                eras[key].append(r)
    silent = set()
    for span in scenario.silent.values():
        if span:
            silent.update(range(span[0], span[1] + 1))
    probe_only = set()
    for span in scenario.probe_only.values():
        if span:
            probe_only.update(range(span[0], span[1] + 1))
    eras["silent"] = sorted(silent)
    eras["probe_only"] = sorted(probe_only)
    faulted = (set(eras["fetch_fault"]) | set(eras["compute_fault"])
               | set(eras["comm_fault"]))
    eras["healthy"] = [r for r in range(scenario.rounds)
                       if r not in faulted and r not in silent
                       and r not in probe_only]
    for k in ("fetch_fault", "compute_fault", "comm_fault"):
        eras[k] = sorted(set(eras[k]) - silent - probe_only)
    return eras


def mean(values: List[float]) -> Optional[float]:
    if not values:
        return None
    return sum(values) / len(values)
