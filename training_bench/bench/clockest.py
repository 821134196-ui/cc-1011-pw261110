"""Clock-offset estimation from probe samples.

A worker cannot tell you its offset.  What it *can* tell you is, at a moment
when the coordinator reads `coord_now`, "my clock reads ts".  The difference
`ts - coord_now` samples the offset plus jitter plus the read latency between
the two stamps.  Taking the median over many samples removes jitter; it does
not remove latency, so the estimate carries a residual that we report rather
than hide.

The estimator is deliberately offline and dumb: it is what a post-mortem tool
would run on a log, and it makes no assumptions the simulator could quietly
satisfy.

Caveats baked in:
  * Fewer than MIN_SAMPLES probes -> no offset at all (returns None).  A
    worker that went silent has *no* usable clock correction; its timestamps
    must be treated as unaligned, not silently trusted.
  * Residual = half the 10-90 percentile spread of the samples, reported as
    `error_ms`.  Consumers use it to decide whether a gap is resolvable.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass
from typing import List, Optional

from ..sim.trace import RunTrace

MIN_SAMPLES = 5


@dataclass(frozen=True)
class OffsetEstimate:
    worker: str
    offset_ms: float
    error_ms: float
    samples: int
    span_ms: float

    def is_usable(self) -> bool:
        return self.samples >= MIN_SAMPLES

    def as_dict(self) -> dict:
        return {
            "worker": self.worker,
            "offset_ms": round(self.offset_ms, 3),
            "error_ms": round(self.error_ms, 3),
            "samples": self.samples,
            "usable": self.is_usable(),
        }


def _pct(sorted_vals: List[float], q: float) -> float:
    if not sorted_vals:
        raise ValueError("empty")
    k = (len(sorted_vals) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def estimate_offset(trace: RunTrace, worker: str) -> Optional[OffsetEstimate]:
    diffs = []
    for ev in trace.probes(worker):
        coord_now = ev.get("coord_now")
        if coord_now is None:
            continue
        diffs.append(ev.ts - float(coord_now))
    if not diffs:
        return None
    diffs.sort()
    off = statistics.median(diffs)
    lo, hi = _pct(diffs, 0.05), _pct(diffs, 0.95)
    err = (hi - lo) / 2.0
    return OffsetEstimate(worker=worker, offset_ms=off, error_ms=err,
                          samples=len(diffs), span_ms=hi - lo)


def estimate_all(trace: RunTrace) -> dict:
    """Offset estimates for every worker that had probes; others omitted."""
    out = {}
    for w in trace.workers:
        est = estimate_offset(trace, w)
        if est is not None:
            out[w] = est
    return out


def correct(ts: float, est: Optional[OffsetEstimate]) -> Optional[float]:
    """Map a worker-local timestamp onto coordinator time, or None."""
    if est is None or not est.is_usable():
        return None
    return ts - est.offset_ms
