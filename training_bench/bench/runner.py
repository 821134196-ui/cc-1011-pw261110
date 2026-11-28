"""Bench runner: scenario -> log -> analysis -> report.

This is what the CLI calls.  Everything is in-memory by default; `--log` writes
the raw JSONL so a person can check the analyser's claims line by line.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Dict, List, Optional, TextIO

from ..sim.eventlog import read_events
from ..sim.scenario import Scenario
from ..sim.simulator import Simulator
from ..sim.trace import trace_from_events
from .attribution import TraceAnalysis, analyze


@dataclass
class RunResult:
    scenario: Scenario
    summary: dict                 # simulator ground truth (for demos/tests)
    trace_events: List[dict]      # raw log lines, parsed
    analysis: TraceAnalysis
    raw_log: Optional[str] = None

    @property
    def elapsed_ms(self) -> float:
        return self.summary["elapsed_true_ms"]


def run_scenario(scenario: Scenario, *, keep_log: bool = True,
                 clock_scale: float = 0.0, log_fp: Optional[TextIO] = None) -> RunResult:
    buf = io.StringIO()
    summary = Simulator(scenario, clock_scale=clock_scale, out=buf).run()
    raw = buf.getvalue()
    if log_fp is not None:
        log_fp.write(raw)
    buf.seek(0)
    parsed = list(read_events(buf))
    trace = trace_from_events(parsed, run_id=f"run-{scenario.seed}",
                              workers=scenario.worker_ids(),
                              rounds=scenario.rounds)
    return RunResult(scenario=scenario, summary=summary, trace_events=parsed,
                     analysis=analyze(trace), raw_log=raw if keep_log else None)
