"""In-memory model of one bench run's trace.

Design notes
------------
* This module knows nothing about *why* a worker is slow.  It only knows what
  was written to the log: events keyed by (worker, round, stage).
* "Unknown" is a first-class value.  `RunTrace.rounds_for(worker)` returns only
  rounds where the worker emitted *something*; a worker that is silent for a
  round simply has no entry.  Callers must loop over the full worker×round
  grid and treat missing as missing.
* Barrier waits are derived rather than stored, because the wait is the gap
  between a worker-local `arrive` and a coordinator-local `release`; that
  requires the clock correction this package exists to provide.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, Iterator, List, Optional, Tuple


@dataclass(frozen=True)
class Event:
    seq: int
    worker: str
    round: int
    phase: str
    ts: float
    # Plugin-specific extra fields kept verbatim so diagnoses can cite them.
    extra: dict = field(default_factory=dict, hash=False)

    def get(self, key: str, default=None):
        return self.extra.get(key, default)


@dataclass
class RunTrace:
    run_id: str
    workers: List[str]
    rounds: int
    events: List[Event]
    footer: Optional[dict] = None
    bad_lines: int = 0
    # Provenance: which clock policy produced this trace.
    meta: dict = field(default_factory=dict)

    # ---- lookup -----------------------------------------------------
    def events_for(self, worker: str, rnd: int) -> List[Event]:
        """Events for one worker/round, in local timestamp order."""
        return sorted(
            (e for e in self.events if e.worker == worker and e.round == rnd),
            key=lambda e: (e.ts, e.seq),
        )

    def stage_ts(self, worker: str, rnd: int, phase: str) -> Optional[float]:
        """First timestamp a worker emitted for a stage, or None."""
        for e in self.events_for(worker, rnd):
            if e.phase == phase:
                return e.ts
        return None

    def probes(self, worker: str) -> List[Event]:
        return [e for e in self.events if e.worker == worker and e.phase == "probe"]

    def barrier_arrivals(self, rnd: int) -> Dict[str, float]:
        return {
            w: ts
            for w in self.workers
            for ts in [self.stage_ts(w, rnd, "arrive")]
            if ts is not None
        }

    def release_ts(self, rnd: int) -> Optional[float]:
        for e in self.events:
            if e.round == rnd and e.phase == "release" and e.get("coordinator"):
                return e.ts
        return None

    def round_start_ts(self, rnd: int) -> Optional[float]:
        for e in self.events:
            if e.round == rnd and e.phase == "round_start" and e.get("coordinator"):
                return e.ts
        return None

    def release_event(self, rnd: int) -> Optional["Event"]:
        for e in self.events:
            if e.round == rnd and e.phase == "release" and e.get("coordinator"):
                return e
        return None

    def missing(self, worker: str, rnd: int) -> bool:
        """True if the worker emitted no events at all for this round."""
        return not self.events_for(worker, rnd)

    def summarize(self) -> dict:
        present = sum(
            1
            for w in self.workers
            for rnd in range(self.rounds)
            if not self.missing(w, rnd)
        )
        total = len(self.workers) * self.rounds
        return {
            "run_id": self.run_id,
            "workers": len(self.workers),
            "rounds": self.rounds,
            "cell_coverage": f"{present}/{total}",
            "bad_lines": self.bad_lines,
        }


def trace_from_events(events: Iterable[dict], *, run_id: str, workers: List[str],
                      rounds: int) -> RunTrace:
    """Build a RunTrace from raw JSONL dicts (including the footer)."""
    evs: List[Event] = []
    footer = None
    bad = 0
    seen_workers = set()
    for raw in events:
        if "_bad_line" in raw:
            bad += 1
            continue
        worker = raw.get("worker")
        if worker is None:
            bad += 1
            continue
        if raw.get("phase") == "run" and raw.get("footer") is True:
            footer = raw
            continue
        try:
            seq = int(raw["seq"])
            rnd = int(raw["round"])
            ts = float(raw["ts"])
            phase = str(raw["phase"])
        except (KeyError, TypeError, ValueError):
            bad += 1
            continue
        seen_workers.add(worker)
        extra = {
            k: v
            for k, v in raw.items()
            if k not in ("seq", "worker", "round", "phase", "ts")
        }
        evs.append(Event(seq, worker, rnd, phase, ts, extra))
    special = {"__coord__", "__run__"}
    seen_workers -= special
    if footer is not None:
        workers = sorted(set(workers) | seen_workers)
    return RunTrace(run_id=run_id, workers=sorted(workers), rounds=rounds,
                    events=evs, footer=footer, bad_lines=bad)


def grid(trace: RunTrace) -> Iterator[Tuple[str, int]]:
    """Every (worker, round) cell, present or not."""
    for w in trace.workers:
        for rnd in range(trace.rounds):
            yield w, rnd
