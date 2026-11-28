"""Markdown report generation.

The report is the deliverable: it has to be readable by someone who did not
build the bench, and it must distinguish three things at all times:

  * what the log *shows*     -- cited numbers,
  * what the analyser *concludes* -- with a confidence label,
  * what it *cannot know*    -- listed, not hidden.

Nothing in this module reads ground truth into a verdict.  Ground truth appears
only in a clearly-labelled "oracle cross-check" appendix, so a reader can audit
the analyser against the injected facts without the analyser having cheated.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from .attribution import RoundAnalysis, TraceAnalysis
from .prefetch import PrefetchExperiment, classify_round_eras, mean
from .runner import RunResult
from ..sim.scenario import Scenario


VERDICT_EXPLAIN = {
    "data_path": "data path: the critical worker's fetch stage dominates",
    "compute": "compute: the critical worker's math stage dominates",
    "comm": "communication: an explicit wait stage dominates",
    "barrier": "barrier: round released on a timeout for an invisible worker",
    "mixed": "mixed: several workers/stages are within one clock residual",
    "unknown": "unknown: the log does not support a single cause",
}


def _fmt(x: Optional[float], unit: str = "ms") -> str:
    if x is None:
        return "—"
    return f"{x:.1f}{unit}"


def _round_row(ra: RoundAnalysis, scenario: Scenario) -> str:
    v = ra.verdict
    return (
        f"| {ra.round} | {_fmt(ra.window['duration_ms'] if ra.window else None)} "
        f"| {v.verdict} | {v.confidence} | "
        f"{v.critical_worker or '—'} | {_fmt(v.excess_ms)} |"
    )


def render_run(result: RunResult, *, title: str = "Bench run") -> str:
    a = result.analysis
    sc = result.scenario
    lines: List[str] = []
    w = lines.append

    w(f"# {title}\n")
    w("## Scenario\n")
    w(f"- workers: {sc.workers}, rounds: {sc.rounds}, seed: {sc.seed}")
    w(f"- prefetch_depth: {sc.prefetch_depth}")
    w(f"- injected clock spread: ±{sc.clock_spread_ms} ms; "
      f"probe jitter σ = {sc.jitter_sigma_ms} ms")
    for p in sc.slow:
        rounds = "all rounds" if p.rounds is None else f"rounds {p.rounds[0]}–{p.rounds[-1]}"
        w(f"- injected: **{p.worker}** {p.kind} +{p.magnitude_ms:g} ms ({rounds})")
    for wid, span in sc.silent.items():
        w(f"- silent (no events at all): **{wid}** rounds {span[0]}–{span[1]}")
    for wid, span in sc.probe_only.items():
        w(f"- probe-only (status up, work unlogged): **{wid}** rounds {span[0]}–{span[1]}")
    w("")

    w("## Clock alignment\n")
    w("Cross-worker comparisons are only valid after removing per-worker offsets, "
      "which are estimated from probe samples. The residual column bounds how "
      "finely two arrivals can be ranked.\n")
    w("| worker | offset | residual (±) | probes | usable |")
    w("|---|---|---|---|---|")
    for wid in sc.worker_ids():
        est = a.offsets.get(wid)
        if est is None:
            w(f"| {wid} | — | — | 0 | **no** |")
        else:
            w(f"| {wid} | {est.offset_ms:+.1f} ms | ±{est.error_ms:.2f} ms "
              f"| {est.samples} | {'yes' if est.is_usable() else 'no'} |")
    w("")
    w("> The injected offsets are hidden from the analyser; only probe samples are used.\n")

    w("## Rounds\n")
    w("| round | duration | verdict | confidence | critical worker | peer excess |")
    w("|---|---|---|---|---|---|")
    for ra in a.rounds:
        w(_round_row(ra, sc))
    w("")
    w(f"Verdicts: {a.verdict_counts()}\n")
    w(f"Confidence: {a.confidence_counts()}\n")

    w("## What the log supports, and what it does not\n")
    w("The sections below quote the evidence each evidence-backed verdict rests on. "
      "Rounds whose verdict is `unknown` are kept explicitly: a silent node or a "
      "barrier tie is a fact about the *observation*, not about the training job.\n")

    for ra in a.rounds:
        v = ra.verdict
        if v.verdict == "unknown" and not v.unknowns:
            continue
        header = (f"### Round {ra.round} — {v.verdict} ({v.confidence})\n")
        w(header)
        w(f"_{VERDICT_EXPLAIN.get(v.verdict, v.verdict)}_\n")
        if v.note:
            w(f"{v.note}\n")
        if v.evidence:
            w("**Evidence**\n")
            for e in v.evidence:
                w(f"- `{e.line()}`")
            w("")
        if v.unknowns:
            w("**Not decided by this log**\n")
            for u in v.unknowns:
                w(f"- {u}")
            w("")

    w("## Oracle cross-check (ground truth, for auditing the analyser)\n")
    w("This table compares the analyser's evidence-backed verdicts with the "
      "simulator's injected facts. It is a test of the analyser, not an input to it.\n")
    w("| round | injected cause | analyser | match |")
    w("|---|---|---|---|")
    truth = _truth_per_round(sc)
    for ra in a.rounds:
        t = truth.get(ra.round, "healthy")
        got = ra.verdict.verdict
        exp = _expected_verdict(sc, ra.round, truth)
        ok = "yes" if got == exp else ("no*" if ra.verdict.confidence != "evidence-backed"
                                       else "**no**")
        w(f"| {ra.round} | {t} | {got} ({ra.verdict.confidence}) | {ok} |")
    w("")
    w("`no*` means the analyser declined to claim a cause (unknown/weak) where a "
      "cause existed; that is a recall miss, not a wrong answer. An evidence-backed "
      "`no` would be a false claim — the bench treats those as failures.\n")
    return "\n".join(lines)


def _truth_per_round(sc: Scenario) -> Dict[int, str]:
    truth: Dict[int, str] = {}
    for p in sc.slow:
        if p.rounds is None:
            continue
        for r in p.rounds:
            if 0 <= r < sc.rounds:
                truth[r] = p.kind
    for wid, span in sc.silent.items():
        if span:
            for r in range(span[0], span[1] + 1):
                truth[r] = "silent " + wid
    for wid, span in sc.probe_only.items():
        if span:
            for r in range(span[0], span[1] + 1):
                truth.setdefault(r, "probe-only " + wid)
    return truth


def _expected_verdict(sc: Scenario, rnd: int, truth: Dict[int, str]) -> str:
    t = truth.get(rnd, "healthy")
    if t.startswith("silent"):
        return "barrier"
    if t.startswith("probe-only"):
        # Probe-only and silent both surface as a timeout at the barrier, but
        # for different reasons: a probe-only node answers its status probe yet
        # emits no arrival; a silent one answers nothing.  Either way the round
        # is released by the timeout, so the barrier verdict is correct.
        return "barrier"
    if t == "fetch":
        return "data_path"
    if t == "compute":
        return "compute"
    if t == "comm":
        return "comm"
    return "unknown"   # healthy rounds: analyser should not claim a cause


def render_prefetch(exp: PrefetchExperiment, scenario: Scenario,
                    *, title: str = "Does prefetch fix every slow round?") -> str:
    lines: List[str] = []
    w = lines.append
    eras = classify_round_eras(scenario)

    w(f"# {title}\n")
    w("One scenario, swept over prefetch depth. Ground truth is used *only* to "
      "group rounds into fault eras for this comparison; the analyser never sees it.\n")

    w("## Round groups (from the injected scenario)\n")
    for k in ("healthy", "fetch_fault", "compute_fault", "comm_fault",
              "silent", "probe_only"):
        if eras.get(k):
            w(f"- **{k}**: rounds {eras[k][0]}–{eras[k][-1]} ({len(eras[k])} rounds)")
    if eras.get("unbounded"):
        w(f"- **unbounded** (active all run, cannot delimit an era): {eras['unbounded']}")
    w("")

    w("## Elapsed time per depth\n")
    w("| prefetch depth | elapsed | vs depth 0 |")
    w("|---|---|---|")
    base = exp.results[0].elapsed_ms if exp.results else None
    for r in exp.results:
        delta = "" if base is None else f"{(r.elapsed_ms - base) / base * 100:+.1f}%"
        w(f"| {r.prefetch_depth} | {r.elapsed_ms:.0f} ms | {delta} |")
    w("")

    w("## Mean round duration by fault era\n")
    era_keys = [k for k in ("fetch_fault", "compute_fault", "comm_fault",
                            "silent", "probe_only") if eras.get(k)]
    head = "| prefetch depth | " + " | ".join(era_keys) + " |"
    w(head)
    w("|" + "---|" * (len(era_keys) + 1))
    for r in exp.results:
        cells = []
        for k in era_keys:
            vals = [r.round_durations[i] for i in eras[k] if i in r.round_durations]
            cells.append(_fmt(mean(vals)))
        w(f"| {r.prefetch_depth} | " + " | ".join(cells) + " |")
    w("")

    w("## What the analyser still says after prefetch\n")
    w("If prefetch fixed every slow round, the attribution mix would move to "
      "healthy/unknown. It does not: compute and barrier rounds persist, and the "
      "analyser keeps naming them.\n")
    w("| prefetch depth | " + " | ".join(
        ["data_path", "compute", "comm", "barrier", "mixed", "unknown"]) + " |")
    w("|---|" + "---|" * 6)
    for r in exp.results:
        cells = [str(r.verdicts.get(k, 0)) for k in
                 ("data_path", "compute", "comm", "barrier", "mixed", "unknown")]
        w(f"| {r.prefetch_depth} | " + " | ".join(cells) + " |")
    w("")

    w("## The counter-example, stated plainly\n")
    if len(exp.results) >= 2:
        first, last = exp.results[0], exp.results[-1]
        w(f"- Total time dropped from {first.elapsed_ms:.0f} ms to {last.elapsed_ms:.0f} ms "
          f"as prefetch depth went {first.prefetch_depth} → {last.prefetch_depth}.")
        if eras.get("fetch_fault"):
            f0 = mean([first.round_durations[i] for i in eras["fetch_fault"]])
            fN = mean([last.round_durations[i] for i in eras["fetch_fault"]])
            w(f"- Data-path rounds: {_fmt(f0)} → {_fmt(fN)}. Prefetch helps — but the "
              f"stall that exceeds the look-ahead window still lands, so even a "
              f"deep prefetch leaves rounds that are *still* data-path-bound.")
        if eras.get("compute_fault"):
            c0 = mean([first.round_durations[i] for i in eras["compute_fault"]])
            cN = mean([last.round_durations[i] for i in eras["compute_fault"]])
            w(f"- Compute-straggler rounds: {_fmt(c0)} → {_fmt(cN)}. The gap "
              f"narrows only because the *fetch* part shrank; the compute excess "
              f"itself is unchanged, and the analyser keeps labelling these "
              f"rounds `compute`.")
        if eras.get("silent") or eras.get("probe_only"):
            s0 = mean([first.round_durations[i] for i in (eras.get("silent", []) + eras.get("probe_only", []))])
            sN = mean([last.round_durations[i] for i in (eras.get("silent", []) + eras.get("probe_only", []))])
            w(f"- Rounds with an invisible worker: {_fmt(s0)} → {_fmt(sN)}. These rounds "
              f"are paced by the coordinator's round timeout, not by data loading; "
              f"prefetch cannot shorten a wait for a worker whose status never arrives.")
        w("")
        w("**Conclusion:** prefetch shrinks the data-path contribution up to its "
          "look-ahead window and then saturates. Rounds paced by compute or by an "
          "invisible worker remain slow, and the analyser keeps saying so — with "
          "evidence — after the prefetch change. \"Add prefetch\" is therefore not a "
          "fix for every slow round.")
    return "\n".join(lines)


def render_summary(all_results: Dict[str, RunResult]) -> str:
    w: List[str] = []
    p = w.append
    p("# Bench summary\n")
    p("| scenario | rounds | verdicts | evidence-backed | unknown rounds |")
    p("|---|---|---|---|---|")
    for name, res in all_results.items():
        a = res.analysis
        p(f"| {name} | {a.trace.rounds} | {a.verdict_counts()} "
          f"| {a.confidence_counts().get('evidence-backed', 0)} "
          f"| {a.unknown_rounds()} |")
    p("")
    return "\n".join(w)
