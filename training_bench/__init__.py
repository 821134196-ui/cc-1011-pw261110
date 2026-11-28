"""training_bench — a local training-job dress rehearsal bench.

The bench runs several worker processes that all meet at a per-round barrier.
Each worker records *stage events* (data fetch / compute / barrier wait /
checkpoint).  Events carry the worker's own wall clock, which may be offset
from the coordinator's clock; the recorder samples that offset separately so
later analysis can correct for it.

Everything here is standard-library only.
"""

__all__ = ["clock", "eventlog", "stages", "trace"]
