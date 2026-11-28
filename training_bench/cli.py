"""Command-line entry point for the training-job bench.

Examples
--------
    python -m training_bench.cli run three_kinds
    python -m training_bench.cli run silence --log out.jsonl
    python -m training_bench.cli sweep --depths 0 1 2 3
    python -m training_bench.cli all --outdir reports

`--real` makes the simulator sleep roughly the modeled durations so the job
can be watched with `tail -f`; it does not change the numbers in the log.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

from .bench.prefetch import run_prefetch_sweep
from .bench.report import render_prefetch, render_run, render_summary
from .bench.runner import run_scenario
from .sim.eventlog import read_events
from .sim.realsim import RealRun
from .sim.trace import trace_from_events
from .bench.attribution import analyze
from .bench.scenarios import SCENARIOS, prefetch_reality


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path}")


def cmd_run(args: argparse.Namespace) -> int:
    factory = SCENARIOS[args.scenario]
    sc = factory()
    log_fp = open(args.log, "w", encoding="utf-8") if args.log else None
    try:
        res = run_scenario(sc, log_fp=log_fp, clock_scale=1.0 if args.real else 0.0)
    finally:
        if log_fp:
            log_fp.close()
    text = render_run(res, title=f"Bench run — {args.scenario}")
    if args.verbose:
        print(text)
    else:
        print(text.split("## Rounds")[0])
        print("## Summary")
        print(f"verdicts: {res.analysis.verdict_counts()}")
        print(f"confidence: {res.analysis.confidence_counts()}")
        print(f"unknown rounds: {res.analysis.unknown_rounds()}")
    if args.md:
        _write(Path(args.md), text)
    if args.json:
        payload = {
            "scenario": args.scenario,
            "elapsed_ms": res.elapsed_ms,
            "analysis": res.analysis.as_dict(),
            "ground_truth": res.summary,
        }
        _write(Path(args.json), json.dumps(payload, indent=2))
    return 0


def cmd_sweep(args: argparse.Namespace) -> int:
    exp = run_prefetch_sweep(prefetch_reality, depths=args.depths)
    text = render_prefetch(exp, prefetch_reality())
    if args.verbose:
        print(text)
    else:
        print(text.split("## The counter-example")[0])
        print(text.split("## The counter-example")[-1])
    if args.md:
        _write(Path(args.md), text)
    if args.json:
        _write(Path(args.json), json.dumps(exp.as_dict(), indent=2))
    return 0


def cmd_real(args: argparse.Namespace) -> int:
    """Actually fork one process per worker and run them at a real barrier."""
    sc = SCENARIOS[args.scenario]()
    # Real runs sleep, so keep the default small; --rounds overrides.
    if args.rounds:
        sc.rounds = args.rounds
    buf = io.StringIO()
    summary = RealRun(sc, out=buf).run()
    if args.log:
        Path(args.log).write_text(buf.getvalue(), encoding="utf-8")
        print(f"wrote {args.log}")
    buf.seek(0)
    tr = trace_from_events(read_events(buf), run_id="real",
                           workers=sc.worker_ids(), rounds=sc.rounds)
    a = analyze(tr)
    print(f"real processes: {summary.get('real_processes')} "
          f"({sc.workers} workers x {sc.rounds} rounds, "
          f"{summary['elapsed_true_ms']:.0f} ms wall)")
    print(f"verdicts: {a.verdict_counts()}")
    print(f"confidence: {a.confidence_counts()}")
    for ra in a.rounds:
        v = ra.verdict
        print(f"  round {ra.round}: {v.verdict} ({v.confidence}) "
              f"critical={v.critical_worker} {v.note}")
    return 0


def cmd_all(args: argparse.Namespace) -> int:
    outdir = Path(args.outdir)
    results = {}
    for name, factory in SCENARIOS.items():
        res = run_scenario(factory())
        results[name] = res
        _write(outdir / f"{name}.md", render_run(res, title=f"Bench run — {name}"))
        _write(outdir / f"{name}.json", json.dumps(
            {"scenario": name, "elapsed_ms": res.elapsed_ms,
             "analysis": res.analysis.as_dict(), "ground_truth": res.summary},
            indent=2))
    exp = run_prefetch_sweep(prefetch_reality, depths=args.depths)
    _write(outdir / "prefetch.md", render_prefetch(exp, prefetch_reality()))
    _write(outdir / "prefetch.json", json.dumps(exp.as_dict(), indent=2))
    summary = render_summary(results)
    _write(outdir / "summary.md", summary)
    print(summary)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="training_bench",
                                     description="local training-job rehearsal bench")
    sub = parser.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run one named scenario")
    r.add_argument("scenario", choices=sorted(SCENARIOS))
    r.add_argument("--log", help="write the raw JSONL event log here")
    r.add_argument("--md", help="write the markdown report here")
    r.add_argument("--json", help="write the analysis JSON here")
    r.add_argument("--verbose", action="store_true", help="print the full report")
    r.add_argument("--real", action="store_true",
                   help="sleep roughly the modeled durations (watchable with tail -f)")
    r.set_defaults(func=cmd_run)

    s = sub.add_parser("sweep", help="prefetch depth sweep / counter-example")
    s.add_argument("--depths", type=int, nargs="+", default=[0, 1, 2, 3])
    s.add_argument("--md")
    s.add_argument("--json")
    s.add_argument("--verbose", action="store_true")
    s.set_defaults(func=cmd_sweep)

    real = sub.add_parser("real", help="fork real worker processes at a real barrier")
    real.add_argument("scenario", choices=sorted(SCENARIOS), nargs="?", default="healthy")
    real.add_argument("--rounds", type=int, default=0,
                      help="override round count (real runs sleep, so keep small)")
    real.add_argument("--log", help="write the raw JSONL event log here")
    real.set_defaults(func=cmd_real)

    a = sub.add_parser("all", help="run every scenario and the sweep into a directory")
    a.add_argument("--outdir", default="reports")
    a.add_argument("--depths", type=int, nargs="+", default=[0, 1, 2, 3])
    a.set_defaults(func=cmd_all)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
