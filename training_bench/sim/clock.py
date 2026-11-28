"""Clock model: per-worker offsets and per-read jitter.

Timestamps written by a worker are in the worker's *local* clock:

    local = true + offset(worker) + jitter(sample)

`offset` is a per-worker constant ("this node's clock is +300 ms").
`jitter` is a small per-read perturbation, which is what an offset estimator
can never fully remove; keeping it makes the analysis honest about residual
error instead of pretending the correction is exact.

The bench injects the offset and *tells the analysis to estimate it*, so the
same JSONL is a realistic input for the estimator.
"""

from __future__ import annotations

import hashlib
import random


def deterministic_offset(worker_id: str, *, spread_ms: int = 400) -> int:
    """A stable, seed-free offset for a worker.

    Derived from the worker id so re-running the same config keeps the same
    clocks, and so offsets look arbitrary (both signs, not ranked by id).
    """
    digest = hashlib.sha256(worker_id.encode()).digest()
    raw = int.from_bytes(digest[:4], "big") % (2 * spread_ms + 1)
    return raw - spread_ms


def jitter_ms(rng: random.Random, sigma_ms: float = 0.4) -> float:
    """Per-read jitter.  Real clocks are not exact; neither is ours."""
    return rng.gauss(0.0, sigma_ms)
