"""The simulator: a local dress rehearsal of a synchronous training job.

True-time timeline (milliseconds, 0 = run start)
-------------------------------------------------
For each round r:

  1. Coordinator stamps round_start.
  2. Every worker runs its round:
        ready -> fetch -> fetch_done -> [wait_start -> wait_done] -> compute
        -> compute_done
     The bracket is present only for a "comm" profile (an AllReduce that
     blocks).  All workers run *concurrently*; the simulator advances virtual
     time by max() of their completion, never by the sum.
  3. Every worker arrives at the barrier.  A worker that the recorder cannot
     see still arrives: it is a real process with a broken status path.
  4. The coordinator releases.  If every expected worker reported its
     arrival, release = max(true arrivals).  If some did not, the coordinator
     has no way to know, so it also waits `patience` past the last reported
     arrival.  Release = max(all true arrivals, last_reported + patience).
     A silent worker therefore *really* slows the round down -- this is not
     an artefact of the analyser.

Silence model
-------------
  silent[wid]      = (a, b)  -> recorder writes nothing for rounds a..b.
  probe_only[wid]  = (a, b)  -> recorder writes probe samples only.
Neither affects the simulator's timing; both affect what is *knowable*.

Clock model
-----------
Worker events are stamped worker-local: ts = true + offset + jitter.
Every live worker emits one probe sample per round (round -1) carrying the
coordinator's reading of true time at that instant, so an offset can be
estimated as median(ts - coord_now) over samples.  Jitter means the estimate
is not exact.

The simulator writes only what the recorder would; ground truth stays out of
the log.  The returned summary carries ground truth for tests/demos.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, TextIO

from .clock import deterministic_offset, jitter_ms
from .eventlog import dump_event, dump_run
from .scenario import Scenario, SlowProfile

# Sentinel: a scenario value of `None` in silent/probe_only means "all rounds".
_WHOLE_RUN = object()


@dataclass
class _SimWorker:
    wid: str
    offset_ms: float
    rng: random.Random
    seq: int = 0


class Simulator:
    """Deterministic-per-seed twin of a training job.

    `clock_scale` is the only bridge to real time.  At 0.0 the virtual
    timeline is computed instantly.  At >0 the process sleeps for that
    fraction of each modeled duration, so a `--real` run can be watched with
    `tail -f`; the numbers stamped in the log are always the modeled ones.
    """

    def __init__(self, scenario: Scenario, *, clock_scale: float = 0.0,
                 out: Optional[TextIO] = None):
        self.sc = scenario
        self.clock_scale = clock_scale
        self.out = out
        self.rng = random.Random(scenario.seed)
        self.by_id: Dict[str, _SimWorker] = {
            w: _SimWorker(
                wid=w,
                offset_ms=float(deterministic_offset(w, spread_ms=scenario.clock_spread_ms)),
                rng=random.Random(f"{scenario.seed}:{w}"),
            )
            for w in scenario.worker_ids()
        }
        self.true_now = 0.0
        self.coord_seq = 0

    # ---- clocks --------------------------------------------------------
    def _coord_ts(self) -> float:
        return self.true_now + jitter_ms(self.rng, self.sc.jitter_sigma_ms)

    def _advance(self, ms: float) -> None:
        if ms <= 0:
            return
        self.true_now += ms
        if self.clock_scale > 0:
            time.sleep(ms / 1000.0 * self.clock_scale)

    def _emit(self, w: _SimWorker, phase: str, rnd: int, at: float,
              extra: Optional[dict] = None) -> None:
        w.seq += 1
        ev = {
            "seq": w.seq,
            "worker": w.wid,
            "round": rnd,
            "phase": phase,
            "ts": at + w.offset_ms + jitter_ms(w.rng, self.sc.jitter_sigma_ms),
        }
        if extra:
            ev.update(extra)
        if self.out is not None:
            dump_event(self.out, ev)

    def _emit_coord(self, phase: str, rnd: int, extra: Optional[dict] = None) -> None:
        self.coord_seq += 1
        ev = {
            "seq": -self.coord_seq,          # disjoint negative seq space
            "worker": "__coord__",
            "round": rnd,
            "phase": phase,
            "ts": self._coord_ts(),
            "coordinator": True,
        }
        if extra:
            ev.update(extra)
        if self.out is not None:
            dump_event(self.out, ev)

    # ---- visibility ----------------------------------------------------
    @staticmethod
    def _in_span(span, rnd: int) -> bool:
        """True if `rnd` falls inside a configured visibility span.

        `None` as a span means "the whole run" for the `silent`/`probe_only`
        maps; that is how a worker that never reports is spelled.  A missing
        map entry (the worker not in the dict) is a different thing and is
        handled by the callers, which check membership first.
        """
        if span is _WHOLE_RUN:
            return True
        if not span:            # () = worker not configured at all
            return False
        return span[0] <= rnd <= span[1]

    def _silent_span(self, wid: str):
        if wid not in self.sc.silent:
            return ()
        return _WHOLE_RUN if self.sc.silent[wid] is None else self.sc.silent[wid]

    def _probe_only_span(self, wid: str):
        if wid not in self.sc.probe_only:
            return ()
        return _WHOLE_RUN if self.sc.probe_only[wid] is None else self.sc.probe_only[wid]

    def _work_reported(self, wid: str, rnd: int) -> bool:
        return not (self._in_span(self._silent_span(wid), rnd)
                    or self._in_span(self._probe_only_span(wid), rnd))

    def _probe_reported(self, wid: str, rnd: int) -> bool:
        return not self._in_span(self._silent_span(wid), rnd)

    # ---- durations -----------------------------------------------------
    def _round_cost(self, wid: str, rnd: int) -> tuple:
        """(fetch, comm, compute) in ms for one worker's round."""
        w = self.by_id[wid]
        fetch_raw = max(1.0, self.sc.base_fetch_ms + w.rng.gauss(0, self.sc.base_fetch_sigma))
        prof = self.sc.profile_for(wid)
        comm = 0.0
        if prof and prof.active(rnd):
            if prof.kind in ("fetch", "mixed"):
                fetch_raw += max(0.0, prof.magnitude_ms * prof.factor(rnd)
                                 + w.rng.gauss(0, prof.jitter_ms))
            if prof.kind in ("comm", "mixed"):
                comm = max(0.0, prof.magnitude_ms * prof.factor(rnd)
                           + w.rng.gauss(0, prof.jitter_ms))
        compute = max(1.0, self.sc.base_compute_ms + w.rng.gauss(0, self.sc.base_compute_sigma))
        if prof and prof.active(rnd) and prof.kind in ("compute", "mixed"):
            compute += max(0.0, prof.magnitude_ms * prof.factor(rnd)
                           + w.rng.gauss(0, prof.jitter_ms))

        fetch = fetch_raw
        if self.sc.prefetch_depth > 0:
            # Prefetch loads round r+d's data while round r computes.  It can
            # hide up to `window` ms of read time per round; whatever exceeds
            # the window still lands on the critical path at fetch_done.
            # The baseline read is inside every window, so it vanishes; the
            # part of a storage stall beyond the window does not.
            window = self.sc.base_compute_ms * self.sc.prefetch_depth
            fetch = max(0.0, fetch_raw - window)
        return fetch, comm, compute

    def _patience_ms(self) -> float:
        """Coordinator's timeout when some workers have not reported."""
        if self.sc.round_timeout_ms is not None:
            return self.sc.round_timeout_ms
        observed_nominal = self.sc.base_fetch_ms + self.sc.base_compute_ms
        # The timeout is derived from the *expected* normal round, not from
        # ground truth about injected delays.  That matters: a round timeout
        # built from the healthy baseline will fire for a genuinely slow node.
        return self.sc.round_timeout_factor * observed_nominal

    # ---- one worker, one round (concurrent in virtual time) ------------
    def _run_worker_round(self, w: _SimWorker, rnd: int,
                          round_start: float) -> tuple:
        """Return (true barrier-arrival time, stage costs used)."""
        reported = self._work_reported(w.wid, rnd)
        fetch, comm, compute = self._round_cost(w.wid, rnd)

        t = round_start
        if reported:
            self._emit(w, "ready", rnd, at=t)
        t += fetch
        if reported:
            self._emit(w, "fetch_done", rnd, at=t)
        if comm > 0 and reported:
            self._emit(w, "wait_start", rnd, at=t)
            t += comm
            self._emit(w, "wait_done", rnd, at=t)
        elif comm > 0:
            t += comm
        t += compute
        if reported:
            self._emit(w, "compute_done", rnd, at=t)

        if reported:
            self._emit(w, "arrive", rnd, at=t)
        # A worker that does not report its work still arrives at `t`; the
        # caller keeps the true arrival for the ground-truth summary.  Its
        # probe samples (if any) still say *something* about its clock, but
        # nothing about its progress.
        return t, {"fetch": round(fetch, 3), "comm": round(comm, 3),
                   "compute": round(compute, 3)}

    # ---- run -----------------------------------------------------------
    def run(self) -> dict:
        sc = self.sc
        if self.out is not None:
            dump_run(self.out, {
                "footer": True,
                "schema": "training_bench/v1",
                "workers": sc.worker_ids(),
                "rounds": sc.rounds,
                "seed": sc.seed,
                "prefetch_depth": sc.prefetch_depth,
                "clock_spread_ms": sc.clock_spread_ms,
                "simulated": True,
            })

        self._advance(1.0)  # warmup so true_now never equals the "missing" sentinel 0
        summaries = []
        for rnd in range(sc.rounds):
            round_start = self.true_now
            self._emit_coord("round_start", rnd)

            true_arrivals: Dict[str, float] = {}
            stages_true: Dict[str, dict] = {}
            for w in self.by_id.values():
                true_arrivals[w.wid], stages_true[w.wid] = self._run_worker_round(
                    w, rnd, round_start)
                if self._probe_reported(w.wid, rnd):
                    self._emit(w, "probe", -1, at=self.true_now,
                               extra={"coord_now": round(self.true_now, 6)})

            last_visible = round_start
            unreported: List[str] = []
            arrivals_reported = 0
            for wid in self.by_id:
                # The barrier only counts a worker that reported its arrival.
                # A probe-only node is alive but not confirmed at the barrier;
                # a silent node is not confirmed either.
                if self._work_reported(wid, rnd):
                    last_visible = max(last_visible, true_arrivals[wid])
                    arrivals_reported += 1
                else:
                    unreported.append(wid)

            # Modeled time jumps to the last worker's completion.
            self._advance(max(true_arrivals.values()) - self.true_now)

            if unreported:
                deadline = last_visible + self._patience_ms()
                release = max(max(true_arrivals.values()), deadline)
                timed_out = True
                self._advance(release - self.true_now)
            else:
                release = self.true_now
                timed_out = False

            self._emit_coord("release", rnd, {
                "unreported": unreported,
                "timed_out": timed_out,
            })
            summaries.append({
                "round": rnd,
                "release_true_ms": round(release, 3),
                "max_arrival_true_ms": round(max(true_arrivals.values()), 3),
                "unreported": unreported,
                "timed_out": timed_out,
                "arrivals_reported": arrivals_reported,
                "arrivals_true": {k: round(v, 3) for k, v in true_arrivals.items()},
                "stages_true": stages_true,
            })
            self._advance(sc.poll_ms)

        if self.out is not None:
            dump_run(self.out, {
                "footer": True,
                "end": True,
                "rounds": sc.rounds,
                "elapsed_true_ms": round(self.true_now, 3),
            })
        return {
            "scenario": {
                "workers": sc.workers,
                "rounds": sc.rounds,
                "prefetch_depth": sc.prefetch_depth,
                "slow": [
                    {"worker": p.worker, "kind": p.kind,
                     "magnitude_ms": p.magnitude_ms, "rounds": p.rounds}
                    for p in sc.slow
                ],
                "silent": {k: list(v) if v else None for k, v in sc.silent.items()},
                "probe_only": {k: list(v) if v else None for k, v in sc.probe_only.items()},
            },
            "rounds": summaries,
            "elapsed_true_ms": round(self.true_now, 3),
        }
