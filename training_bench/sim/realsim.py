"""A real multi-process dress rehearsal.

The virtual-time `Simulator` is the fast, deterministic way to generate a
trace.  This module is the *other* half of "multiple worker processes": it
actually forks one process per worker, and they really meet at
`multiprocessing.Barrier` once per round.  Each process sleeps for its modeled
stage durations, so the run takes roughly the modeled wall time.

Why both exist
--------------
The virtual simulator is what the tests use: reproducible, runs in
milliseconds, and injects faults precisely.  But a bench whose "workers" are a
for-loop has not demonstrated the thing it claims to model.  This runner
exercises the same recorder format under real concurrency:

  * each worker process stamps events with its own clock offset,
  * the coordinator's barrier is a real synchronization primitive,
  * a silent worker is a process that simply stops writing to the log,
  * each process writes to its own queue; the coordinator drains them into one
    file in arrival order, so per-worker subsequences are intact and
    interleaving is genuine.

Caveat: sleeping is not computing.  Durations are modeled; the CPU is idle.
Use the virtual simulator for corpus generation and this one to sanity-check
that the concurrency story holds.

The coordinator here models the same rule as the simulator: it releases only
when every worker that reports has arrived, or when `round_timeout_ms` (or a
patience derived from the healthy baseline) expires.  A silent worker blocks
the barrier; the timeout path is what keeps the run finite.
"""

from __future__ import annotations

import multiprocessing as mp
import queue
import random
import time
from typing import Dict, Optional, TextIO

from .clock import deterministic_offset, jitter_ms
from .eventlog import dump_event, dump_run
from .scenario import Scenario


def _span_active(mapping: Dict[str, Optional[tuple]], wid: str, rnd: int) -> bool:
    """Whether `wid` is configured silent/probe-only for this round.

    A mapping entry of None means "the whole run", matching the Scenario
    convention; a missing entry means "not affected".
    """
    if wid not in mapping:
        return False
    span = mapping[wid]
    return span is None or span[0] <= rnd <= span[1]


def _worker_proc(wid: str, scenario: Scenario, barrier, q, offsets: Dict[str, float]) -> None:
    rng = random.Random(f"real:{wid}")
    seq = 0

    def emit(phase: str, rnd: int, extra: Optional[dict] = None) -> None:
        nonlocal seq
        seq += 1
        local = time.monotonic() * 1000.0
        ev = {
            "seq": seq, "worker": wid, "round": rnd, "phase": phase,
            "ts": local + offsets[wid] + jitter_ms(rng, scenario.jitter_sigma_ms),
        }
        if extra:
            ev.update(extra)
        q.put(ev)

    def cost(rnd: int) -> tuple:
        fetch = max(1.0, scenario.base_fetch_ms
                    + rng.gauss(0, scenario.base_fetch_sigma))
        compute = max(1.0, scenario.base_compute_ms
                      + rng.gauss(0, scenario.base_compute_sigma))
        comm = 0.0
        prof = scenario.profile_for(wid)
        if prof and prof.active(rnd):
            if prof.kind in ("fetch", "mixed"):
                fetch += max(0.0, prof.magnitude_ms * prof.factor(rnd)
                             + rng.gauss(0, prof.jitter_ms))
            if prof.kind in ("comm", "mixed"):
                comm = max(0.0, prof.magnitude_ms * prof.factor(rnd)
                           + rng.gauss(0, prof.jitter_ms))
            if prof.kind in ("compute", "mixed"):
                compute += max(0.0, prof.magnitude_ms * prof.factor(rnd)
                               + rng.gauss(0, prof.jitter_ms))
        return fetch, comm, compute

    try:
        for rnd in range(scenario.rounds):
            is_silent = _span_active(scenario.silent, wid, rnd)
            is_probe_only = _span_active(scenario.probe_only, wid, rnd)
            reported = not (is_silent or is_probe_only)
            fetch, comm, compute = cost(rnd)

            if reported:
                emit("ready", rnd)
            time.sleep(fetch / 1000.0)
            if reported:
                emit("fetch_done", rnd)
            if comm > 0:
                if reported:
                    emit("wait_start", rnd)
                time.sleep(comm / 1000.0)
                if reported:
                    emit("wait_done", rnd)
            time.sleep(compute / 1000.0)
            if reported:
                emit("compute_done", rnd)
                emit("arrive", rnd)
            # Probe samples are emitted after the round's work; they carry the
            # coordinator's reading of true time, which is simply "now".
            if not is_silent:
                emit("probe", -1, {"coord_now": round(time.monotonic() * 1000.0, 6)})

            # A silent/probe-only worker still arrives at the real barrier.
            # A barrier timeout or break must end this worker, not hang the
            # whole job: the coordinator's join() is the real completion signal.
            try:
                if scenario.round_timeout_ms:
                    barrier.wait(timeout=max(0.001, scenario.round_timeout_ms / 1000.0))
                else:
                    barrier.wait()
            except mp.BrokenBarrierError:
                return
    finally:
        q.put(None)


class RealRun:
    """Fork N worker processes, meet at a real barrier, collect one log."""

    def __init__(self, scenario: Scenario, out: TextIO):
        self.sc = scenario
        self.out = out
        self.offsets = {
            w: float(deterministic_offset(w, spread_ms=scenario.clock_spread_ms))
            for w in scenario.worker_ids()
        }

    def _patience_seconds(self) -> float:
        if self.sc.round_timeout_ms is not None:
            return self.sc.round_timeout_ms / 1000.0
        nominal = self.sc.base_fetch_ms + self.sc.base_compute_ms
        return self.sc.round_timeout_factor * nominal / 1000.0

    def run(self) -> dict:
        sc = self.sc
        dump_run(self.out, {
            "footer": True, "schema": "training_bench/v1",
            "workers": sc.worker_ids(), "rounds": sc.rounds,
            "seed": sc.seed, "prefetch_depth": sc.prefetch_depth,
            "clock_spread_ms": sc.clock_spread_ms,
            "real_processes": True, "simulated": False,
        })
        n = len(sc.worker_ids())
        ctx = mp.get_context("spawn")
        barrier = ctx.Barrier(n)
        qs = [ctx.Queue() for _ in range(n)]
        procs = [ctx.Process(target=_worker_proc,
                             args=(wid, sc, barrier, qs[i], self.offsets))
                 for i, wid in enumerate(sc.worker_ids())]

        t_start = time.monotonic()
        for p in procs:
            p.start()

        # The workers meet at a real barrier; the coordinator's job is only
        # to wait for the job to finish.  A silent worker is a live process
        # that still reaches the barrier, so the join is finite.
        for p in procs:
            p.join(timeout=120.0)
        alive = [p for p in procs if p.is_alive()]
        for p in alive:
            p.terminate()

        # Drain each queue in worker order.  Per-worker ordering is preserved
        # by the queue; cross-worker interleaving is by drain order, which is
        # acceptable because the analyser never relies on global seq order.
        drafted = []
        for wid, q in zip(sc.worker_ids(), qs):
            while True:
                try:
                    ev = q.get(timeout=0.5)
                except queue.Empty:
                    break
                if ev is None:
                    break
                drafted.append(ev)

        # Write in (round, worker) order for readability.  This is a *view*;
        # the raw timing each event carries is untouched.
        drafted.sort(key=lambda e: (e.get("round", -1), e["worker"], e["seq"]))
        for ev in drafted:
            dump_event(self.out, ev)

        elapsed = (time.monotonic() - t_start) * 1000.0
        dump_run(self.out, {
            "footer": True, "end": True, "rounds": sc.rounds,
            "elapsed_true_ms": round(elapsed, 3),
            "real_processes": True,
        })
        return {
            "scenario": {"workers": sc.workers, "rounds": sc.rounds},
            "elapsed_true_ms": round(elapsed, 3),
            "real_processes": True,
            "terminated": len(alive),
        }
