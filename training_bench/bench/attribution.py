"""Evidence-based attribution of slow rounds.

The analyser consumes only what a recorder would write: per-worker stage
events in worker-local time, coordinator barrier events in coordinator time,
and probe samples.  It produces, per round:

  * the analysis window (coordinator round_start .. release),
  * per-worker corrected stage timings where they are derivable,
  * the critical (last-arriving) worker on the shared timeline,
  * an attribution verdict with a reason code and cited evidence,
  * an explicit list of what the log cannot decide.

Principles
----------
1. No verdict without evidence.  Every verdict carries `Evidence` records that
   name the log lines used.  Missing evidence yields `unknown`, never a
   default guess.
2. Clock correction is mandatory before cross-worker comparison.  A worker
   with no usable offset estimate cannot be placed on the shared timeline;
   its timings are reported aligned=False, not silently trusted.
3. The comparison baseline is the *peer median*, not the worker's own median.
   A node that is slow in every round has a slow personal median; comparing
   it to itself would hide exactly the thing we are looking for.  So for each
   round we compute the median of the other aligned workers' same stage.
4. "Waiting at the barrier" is a consequence, not a cause.  Attribution
   explains the last arrival; everyone else's wait follows from it.  When
   release is later than every visible arrival (coordinator timeout), the
   cause is an *invisible* worker and the verdict says `barrier` / unknown,
   not a stage.
5. Stages are measured as gaps between adjacent, same-worker events, so the
   worker's common clock offset cancels.  Cross-worker placement uses the
   corrected arrival timestamps and carries the estimator's residual error.

Verdict vocabulary
------------------
    data_path      fetch stage dominates the critical worker's excess vs peers
    compute        compute stage dominates it
    comm           explicit wait_start..wait_done dominates it
    barrier        no visible arrival explains release; the round was released
                   on a timeout while some worker stayed invisible
    unknown        insufficient/contradictory evidence (see unknowns)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..sim.trace import Event, RunTrace
from .clockest import OffsetEstimate, correct, estimate_all

# A stage "dominates" when it accounts for at least this share of the critical
# worker's peer excess *and* is the largest.  A 60/40 split is left unexplained.
DOMINANCE = 0.55
# Peer excess below this is noise: not worth a verdict.
NOISE_MS = 2.0
# Two arrivals closer than this are a tie regardless of estimator error.
MIN_TIE_MS = 1.0


@dataclass(frozen=True)
class Evidence:
    """A citation into the log, with the number it supports."""
    worker: str
    round: int
    kind: str          # "stage_gap" | "peer_compare" | "barrier" | "clock" | "absent"
    detail: str
    value_ms: Optional[float] = None

    def line(self) -> str:
        v = "" if self.value_ms is None else f" = {self.value_ms:.1f}ms"
        return f"[{self.worker} r{self.round}] {self.kind}: {self.detail}{v}"


@dataclass
class StageBreakdown:
    """Derived timings for one worker in one round, on coordinator time."""
    worker: str
    round: int
    fetch_ms: Optional[float] = None        # ready -> fetch_done
    wait_ms: Optional[float] = None         # wait_start -> wait_done (explicit)
    compute_ms: Optional[float] = None      # stage after data is in hand
    work_ms: Optional[float] = None         # ready -> compute_done
    arrive_ms: Optional[float] = None       # ready -> arrive
    ready_ts: Optional[float] = None        # coordinator time
    arrive_ts: Optional[float] = None       # coordinator time
    # The stretch that ends latest relative to peers: "fetch", "comm", "compute".
    dominant_stage: Optional[str] = None
    aligned: bool = True
    alignment_note: str = ""

    def as_dict(self) -> dict:
        return {
            "worker": self.worker,
            "round": self.round,
            "aligned": self.aligned,
            "fetch_ms": _r(self.fetch_ms),
            "wait_ms": _r(self.wait_ms),
            "compute_ms": _r(self.compute_ms),
            "work_ms": _r(self.work_ms),
            "arrive_ms": _r(self.arrive_ms),
            "ready_ts": _r(self.ready_ts),
            "arrive_ts": _r(self.arrive_ts),
            "dominant_stage": self.dominant_stage,
            "alignment_note": self.alignment_note,
        }


def _r(x: Optional[float]) -> Optional[float]:
    return None if x is None else round(x, 2)


@dataclass
class Verdict:
    round: int
    verdict: str
    confidence: str                    # "evidence-backed" | "weak" | "none"
    critical_worker: Optional[str]
    excess_ms: Optional[float]
    evidence: List[Evidence] = field(default_factory=list)
    unknowns: List[str] = field(default_factory=list)
    note: str = ""

    def as_dict(self) -> dict:
        return {
            "round": self.round,
            "verdict": self.verdict,
            "confidence": self.confidence,
            "critical_worker": self.critical_worker,
            "excess_ms": _r(self.excess_ms),
            "evidence": [e.line() for e in self.evidence],
            "unknowns": self.unknowns,
            "note": self.note,
        }


@dataclass
class RoundAnalysis:
    round: int
    window: Optional[dict]
    workers: Dict[str, StageBreakdown]
    verdict: Verdict
    unreported_workers: List[str]

    def as_dict(self) -> dict:
        return {
            "round": self.round,
            "window": self.window,
            "workers": {w: b.as_dict() for w, b in self.workers.items()},
            "unreported_workers": self.unreported_workers,
            "verdict": self.verdict.as_dict(),
        }


# ----------------------------------------------------------------------
# Stage extraction
# ----------------------------------------------------------------------

def _stage_breakdown(trace: RunTrace, worker: str, rnd: int,
                     est: Optional[OffsetEstimate],
                     release_ts: Optional[float]) -> StageBreakdown:
    evs = trace.events_for(worker, rnd)
    b = StageBreakdown(worker=worker, round=rnd)
    if not evs:
        b.aligned = False
        b.alignment_note = "no events recorded this round"
        return b
    if est is None or not est.is_usable():
        b.aligned = False
        b.alignment_note = ("no usable offset estimate; timestamps cannot be "
                            "placed on the coordinator timeline")
        return b

    # Correct each timestamp to coordinator time.  Offsets cancel inside
    # same-worker differences; they matter for cross-worker placement.
    t = {e.phase: correct(e.ts, est) for e in evs}
    ready = t.get("ready")
    fetch_done = t.get("fetch_done")
    wait_start = t.get("wait_start")
    wait_done = t.get("wait_done")
    compute_done = t.get("compute_done")
    arrive = t.get("arrive")

    if ready is not None and fetch_done is not None:
        b.fetch_ms = fetch_done - ready
    if wait_start is not None and wait_done is not None:
        b.wait_ms = wait_done - wait_start
    if compute_done is not None:
        base = wait_done if wait_done is not None else fetch_done
        if base is not None:
            b.compute_ms = compute_done - base
        elif ready is not None:
            b.compute_ms = compute_done - ready
            b.alignment_note = "fetch_done missing; compute measured from ready"
    if compute_done is not None and ready is not None:
        b.work_ms = compute_done - ready
    elif arrive is not None and ready is not None:
        b.work_ms = arrive - ready
    if ready is not None and arrive is not None:
        b.arrive_ms = arrive - ready
        b.ready_ts = ready
        b.arrive_ts = arrive
    return b


def _median(vals: List[float]) -> Optional[float]:
    if not vals:
        return None
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


# ----------------------------------------------------------------------
# Round attribution
# ----------------------------------------------------------------------

def _round_window(trace: RunTrace, rnd: int) -> Optional[dict]:
    start = trace.round_start_ts(rnd)
    release = trace.release_ts(rnd)
    if start is None or release is None:
        return None
    rel_ev = trace.release_event(rnd)
    return {
        "round_start_ms": _r(start),
        "release_ms": _r(release),
        "duration_ms": _r(release - start),
        "coordinator_timed_out": bool(rel_ev.get("timed_out")) if rel_ev else None,
        "unreported_in_log": list(rel_ev.get("unreported", [])) if rel_ev else [],
    }


def _stage_table(breakdowns: List[StageBreakdown]) -> dict:
    """Peer medians and spreads for every comparable stage.

    fetch / compute: a missing pair means "not observed", excluded.  A missing
    wait pair means "did not wait" (zero), because the wait stage only exists
    when a worker emitted wait_start/wait_done.  The spread (MAD, scaled to a
    sigma-like quantity) is the bench's own noise floor for a stage: an
    excess smaller than ~3 of these is not evidence of anything.
    """
    fetch_vals = [b.fetch_ms for b in breakdowns if b.fetch_ms is not None]
    compute_vals = [b.compute_ms for b in breakdowns if b.compute_ms is not None]
    wait_vals = [(b.wait_ms if b.wait_ms is not None else 0.0)
                 for b in breakdowns] if breakdowns else []
    return {
        "fetch": _median(fetch_vals),
        "comm": _median(wait_vals),
        "compute": _median(compute_vals),
        "fetch_noise": _noise(fetch_vals),
        "comm_noise": _noise(wait_vals),
        "compute_noise": _noise(compute_vals),
    }


def _noise(vals: List[float], floor: float = 1.0) -> float:
    """Robust spread estimate: 1.4826 * MAD, floored."""
    if len(vals) < 3:
        return floor
    med = _median(vals)
    mad = _median([abs(v - med) for v in vals])
    return max(floor, 1.4826 * mad)


def _excesses(b: StageBreakdown, peers: dict) -> dict:
    out = {}
    if b.fetch_ms is not None and peers.get("fetch") is not None:
        out["fetch"] = b.fetch_ms - peers["fetch"]
    if peers.get("comm") is not None:
        out["comm"] = (b.wait_ms if b.wait_ms is not None else 0.0) - peers["comm"]
    if b.compute_ms is not None and peers.get("compute") is not None:
        out["compute"] = b.compute_ms - peers["compute"]
    return out


_VERDICT_FOR_STAGE = {"fetch": "data_path", "comm": "comm", "compute": "compute"}


# A stage excess must clear this many pooled-sigma to be treated as evidence.
# Calibrated on the `healthy` scenario: with no injected faults the largest
# per-round dominant-stage z-score observed was 4.3; injected faults of 40ms
# and up produced 6 or more.  6 leaves a margin above calibration noise while
# still detecting small-but-real stragglers.
SIGNIFICANT_SIGMA = 6.0


def _pooled_stage_sigma(trace: RunTrace, estimates: dict) -> Dict[str, float]:
    """One robust sigma per stage, pooled over all rounds.

    This is the analyser's estimate of "how much a stage normally varies
    between workers in a round".  It is estimated from the same per-round
    cross-worker spreads it is used to judge, which is legitimate because
    the estimate is a median over many rounds: a single anomalous round
    cannot pull the reference far.  A stage with fewer than 3 comparable
    workers in a round contributes nothing to that round's spread.
    """
    per_round = {"fetch": [], "compute": [], "comm": []}
    for rnd in range(trace.rounds):
        bs = [b for b in (_stage_breakdown(trace, w, rnd, estimates.get(w), None)
                          for w in trace.workers) if b.aligned]
        if len(bs) < 3:
            continue
        for key, attr in (("fetch", "fetch_ms"), ("compute", "compute_ms"),
                          ("comm", "wait_ms")):
            xs = [(getattr(b, attr) if getattr(b, attr) is not None else 0.0)
                  if key == "comm" else getattr(b, attr) for b in bs]
            xs = [x for x in xs if x is not None]
            if len(xs) >= 3:
                per_round[key].append(_noise(xs))
    return {k: (_median(v) if v else 1.0) for k, v in per_round.items()}


def analyze_round(trace: RunTrace, rnd: int, estimates: dict,
                  pooled_sigma: Optional[dict] = None) -> RoundAnalysis:
    window = _round_window(trace, rnd)
    release = trace.release_ts(rnd)
    breakdowns = {
        w: _stage_breakdown(trace, w, rnd, estimates.get(w), release)
        for w in trace.workers
    }

    unreported = [w for w in trace.workers if trace.missing(w, rnd)]
    rel_ev = trace.release_event(rnd)
    log_unreported = list(rel_ev.get("unreported", [])) if rel_ev else []
    timed_out = bool(window and window.get("coordinator_timed_out"))
    sigma = pooled_sigma or {"fetch": 1.0, "compute": 1.0, "comm": 1.0}

    unknowns: List[str] = []

    def _has_probes(wid: str) -> bool:
        return bool(trace.probes(wid))

    for w in sorted(set(unreported) | set(log_unreported)):
        if w in unreported:
            if _has_probes(w):
                unknowns.append(
                    f"{w}: emitted clock probes but no work-stage events this round; "
                    f"it is alive and its clock is known, but its progress and "
                    f"whether it was the straggler are not in this log")
            else:
                unknowns.append(
                    f"{w}: no events at all this round (neither stage nor probe); "
                    f"its progress and whether it was the straggler are unknowable")
        elif w in log_unreported:
            unknowns.append(
                f"{w}: coordinator marked it unreported but work-stage events "
                f"exist; the status path is inconsistent")

    aligned = [b for b in breakdowns.values()
               if b.aligned and b.arrive_ts is not None and b.arrive_ms is not None]
    if not aligned:
        note = ("no worker had a usable clock alignment; cross-worker timing "
                "is impossible") if breakdowns else "no worker reported this round"
        if log_unreported:
            note += "; coordinator waited on " + ", ".join(log_unreported) + " (invisible)"
        v = Verdict(round=rnd, verdict="unknown", confidence="none",
                    critical_worker=None, excess_ms=None, unknowns=unknowns,
                    note=note)
        return RoundAnalysis(rnd, window, breakdowns, v, unreported)

    # --- who paces the round?  Last arrival on the coordinator timeline,
    # plus anyone indistinguishable from it within the clock residual.
    last = max(aligned, key=lambda b: b.arrive_ts)
    peers = [b for b in aligned if b.worker != last.worker]
    peer_stage = _stage_table(peers)

    err_last = estimates[last.worker].error_ms if estimates.get(last.worker) else 0.0
    co_critical = []
    for b in peers:
        err_b = estimates[b.worker].error_ms if estimates.get(b.worker) else 0.0
        margin = last.arrive_ts - b.arrive_ts
        if margin <= max(err_last + err_b, MIN_TIE_MS):
            co_critical.append(b)

    evidence = [Evidence(last.worker, rnd, "stage_gap",
                         "ready -> arrive (critical worker)", last.arrive_ms)]

    # --- barrier: release later than every visible arrival.  Only explainable
    # by a worker whose status never made it into the log.
    barrier_gap = None
    if release is not None:
        max_arrive = max(b.arrive_ts for b in aligned)
        gap = release - max_arrive
        if gap > max(NOISE_MS, 0.02 * (window["duration_ms"] or 0.0)):
            barrier_gap = gap
            evidence.append(Evidence("coordinator", rnd, "barrier",
                                     "release later than last visible arrival", gap))

    # --- stage attribution per pacing worker, judged in pooled-sigma units.
    peer_work = None
    if peer_stage["fetch"] is not None and peer_stage["compute"] is not None:
        peer_work = peer_stage["fetch"] + (peer_stage["comm"] or 0.0) + peer_stage["compute"]

    pinned: List[tuple] = []       # (worker, stage, excess, z)
    for b in [last] + co_critical:
        exc = _excesses(b, peer_stage)
        if not exc:
            continue
        worker_excess = (b.arrive_ms - peer_work) if peer_work is not None else None
        k, v = max(exc.items(), key=lambda kv: kv[1])
        z = v / max(sigma.get(k, 1.0), 1e-9)
        for k2, v2 in exc.items():
            if k2 != k and v2 > 0 and v2 / max(sigma.get(k2, 1.0), 1e-9) >= SIGNIFICANT_SIGMA:
                evidence.append(Evidence(b.worker, rnd, "peer_compare",
                                         f"{k2} also exceeds peer median by", v2))
        if (worker_excess is not None and worker_excess > NOISE_MS
                and v > 0 and z >= SIGNIFICANT_SIGMA):
            pinned.append((b.worker, k, v, z))
            evidence.append(Evidence(b.worker, rnd, "peer_compare",
                                     f"{k} exceeds peer median by ({z:.1f} sigma)", v))

    # Peer excess of the last arrival (how much of its lateness is explained).
    excess = last.arrive_ms - peer_work if peer_work is not None else None
    if excess is None:
        unknowns.append("too few aligned peers this round to establish a baseline")

    # A genuinely late start, as opposed to a timing artefact.  The margin
    # must exceed the clock residual of both workers plus a small floor; under
    # a 1.5 s offset spread a 3 ms difference is noise, not causality.
    late_start = None
    peer_ready = _median([b.ready_ts for b in peers if b.ready_ts is not None])
    if last.ready_ts is not None and peer_ready is not None:
        ready_err = estimates[last.worker].error_ms if estimates.get(last.worker) else 0.0
        peer_err = _median([estimates[b.worker].error_ms for b in peers
                            if estimates.get(b.worker)]) if peers else 0.0
        late_start = last.ready_ts - peer_ready
        if late_start <= max(NOISE_MS, ready_err + peer_err):
            late_start = None

    # Worker-level significance: is the last arrival far enough above the
    # peer cluster to be a real straggler rather than its jittered edge?
    # This is deliberately independent of the stage z-test: one says "someone
    # is late", the other says "which stage made them late".
    worker_z = None
    if len(peers) >= 2:
        peer_arrivals = [b.arrive_ms for b in peers if b.arrive_ms is not None]
        if len(peer_arrivals) >= 2:
            arr_sigma = _noise(peer_arrivals)
            worker_z = (last.arrive_ms - _median(peer_arrivals)) / max(arr_sigma, 1e-9)

    verdict, confidence, note = "unknown", "none", ""

    if barrier_gap is not None and timed_out:
        verdict = "barrier"
        confidence = "weak"
        who = ", ".join(log_unreported) if log_unreported else "an unreported worker"
        note = (f"round released {barrier_gap:.1f}ms after the last visible arrival; "
                f"the coordinator was waiting on {who}, whose progress is not in "
                f"this log")
        if pinned:
            for w, k, v, z in pinned:
                unknowns.append(
                    f"{w}'s {k} stage is above peers, but the round ended on a "
                    f"timeout; that is a candidate, not the round's cause")
        unknowns.append(f"the {'/'.join(log_unreported) or 'silent'} worker's own "
                        f"stage costs are unmeasured")
    elif co_critical and pinned:
        verdict = (_VERDICT_FOR_STAGE[pinned[0][1]]
                   if len({p[1] for p in pinned}) == 1 else "mixed")
        confidence = "weak"
        names = ", ".join(f"{w}:{k}+{v:.1f}ms" for w, k, v, _ in pinned)
        note = (f"{1 + len(co_critical)} workers arrive within clock error; "
                f"attributable stage excesses are {names}. The log does not "
                f"rank them")
        if len({p[1] for p in pinned}) > 1:
            unknowns.append("several workers/stages are within one clock residual "
                            "of the barrier; no single cause is provable")
    elif pinned and late_start is not None:
        w, k, v, z = pinned[0]
        verdict = "unknown"
        confidence = "none"
        note = (f"{w} started {late_start:.1f}ms after peers and arrived last; "
                f"its {k} excess ({v:.1f}ms, {z:.1f} sigma) is real but a late "
                f"start this large points upstream")
        unknowns.append("late start traces to the previous round's release; "
                        "cross-round causality not established")
    elif pinned:
        w, k, v, z = pinned[0]
        verdict = _VERDICT_FOR_STAGE[k]
        # evidence-backed only if the *worker* is also a clear outlier; a
        # stage excess alone, with the worker inside the cluster, is weaker.
        if worker_z is not None and worker_z >= SIGNIFICANT_SIGMA:
            confidence = "evidence-backed"
        else:
            confidence = "weak"
        note = (f"{w} arrives last; its {k} stage is {v:.1f}ms above the peer "
                f"median ({z:.1f} sigma)"
                + (f"; peer-excess {excess:.1f}ms" if excess is not None else ""))
    elif excess is not None and excess > NOISE_MS:
        note = "the last arrival is later than peers but no stage clears significance"
        unknowns.append("excess is real but unattributed; possible causes include "
                        "scheduling, contention, or several small effects")
    else:
        note = "no worker is meaningfully later than its peers this round"

    return RoundAnalysis(rnd, window, breakdowns,
                         Verdict(round=rnd, verdict=verdict, confidence=confidence,
                                 critical_worker=last.worker, excess_ms=excess,
                                 evidence=evidence, unknowns=unknowns, note=note),
                         unreported)


# ----------------------------------------------------------------------
# Whole-trace view
# ----------------------------------------------------------------------

@dataclass
class TraceAnalysis:
    trace: RunTrace
    offsets: Dict[str, OffsetEstimate]
    rounds: List[RoundAnalysis]
    sigma: Dict[str, float] = field(default_factory=dict)

    def verdict_counts(self) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for ra in self.rounds:
            out[ra.verdict.verdict] = out.get(ra.verdict.verdict, 0) + 1
        return out

    def confidence_counts(self) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for ra in self.rounds:
            out[ra.verdict.confidence] = out.get(ra.verdict.confidence, 0) + 1
        return out

    def blamed_workers(self) -> Dict[str, int]:
        """Evidence-backed attributions per worker."""
        out: Dict[str, int] = {}
        for ra in self.rounds:
            if (ra.verdict.confidence == "evidence-backed"
                    and ra.verdict.critical_worker):
                w = ra.verdict.critical_worker
                out[w] = out.get(w, 0) + 1
        return out

    def unknown_rounds(self) -> List[int]:
        return [ra.round for ra in self.rounds if ra.verdict.verdict == "unknown"]

    def as_dict(self) -> dict:
        return {
            "run_id": self.trace.run_id,
            "workers": self.trace.workers,
            "rounds": self.trace.rounds,
            "offsets": {w: e.as_dict() for w, e in self.offsets.items()},
            "pooled_stage_sigma_ms": {k: round(v, 2) for k, v in self.sigma.items()},
            "verdict_counts": self.verdict_counts(),
            "confidence_counts": self.confidence_counts(),
            "blamed_workers": self.blamed_workers(),
            "unknown_rounds": self.unknown_rounds(),
            "rounds_detail": [ra.as_dict() for ra in self.rounds],
        }


def analyze(trace: RunTrace) -> TraceAnalysis:
    estimates = estimate_all(trace)
    sigma = _pooled_stage_sigma(trace, estimates)
    rounds = [analyze_round(trace, rnd, estimates, sigma)
              for rnd in range(trace.rounds)]
    return TraceAnalysis(trace=trace, offsets=estimates, rounds=rounds,
                         sigma=sigma)
