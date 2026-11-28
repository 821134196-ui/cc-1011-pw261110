"""Declarative scenario: who is slow, when, and how.

The scenario is the *ground truth* the simulator obeys and the analyser never
sees.  Being explicit here means "slow node" is a reproducible property, not a
mood, and the tests can assert that an analysis recovers a fact the simulator
injected.

Units are milliseconds throughout.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class SlowProfile:
    """One worker's injected deviation from the baseline.

    kind:
      "fetch"         -- data path stalls (I/O, queueing, remote read)
      "compute"       -- forward/backward math gets slower
      "comm"          -- an AllReduce/collective or peer exchange blocks it
      "mixed"         -- more than one of the above on different rounds
    rounds: rounds where the deviation is active; None means "the profile's
            own `magnitude` schedule decides".  Semantics are per-kind; see
            Simulator.
    magnitude_ms: base size of the delay.
    jitter_ms:    per-round variation (+/-), so a median is meaningful and a
                  single round cannot be over-read.
    schedule:     optional per-round multipliers (round index -> factor); used
                  to model "gets worse over time" without hardcoding it in
                  the analyser.
    """

    worker: str
    kind: str
    magnitude_ms: float = 0.0
    jitter_ms: float = 0.0
    schedule: Dict[int, float] = field(default_factory=dict)
    rounds: Optional[List[int]] = None

    def factor(self, rnd: int) -> float:
        if rnd in self.schedule:
            return self.schedule[rnd]
        return 1.0

    def active(self, rnd: int) -> bool:
        if self.rounds is not None:
            return rnd in self.rounds
        return self.factor(rnd) > 0.0


@dataclass
class Scenario:
    workers: int = 6
    rounds: int = 24
    seed: int = 7

    # Baselines: per-worker, constant across rounds unless a profile says so.
    base_fetch_ms: float = 90.0
    base_compute_ms: float = 150.0
    base_fetch_sigma: float = 8.0
    base_compute_sigma: float = 10.0

    # Barrier slack: coordinator polls arrivals on this interval (ms).
    poll_ms: float = 5.0

    # Coordinator's patience when a worker has not reported its arrival.
    # Modelled as a multiple of (base fetch + base compute + largest injected
    # delay); `None` means use that default.  A real trainer would typically
    # use a fixed or heuristically derived round timeout.
    round_timeout_factor: float = 1.5
    round_timeout_ms: Optional[float] = None

    # Clock model.
    clock_spread_ms: int = 400       # per-worker offset, symmetric
    jitter_sigma_ms: float = 0.4     # per-sample read jitter

    # Workers that stop emitting status for a stretch of rounds.
    # Maps worker -> (first_round, last_round) inclusive, or -> None for
    # "silent for the whole run".
    silent: Dict[str, Optional[tuple]] = field(default_factory=dict)

    # Optional: workers whose *probe* keeps reporting but whose work stages
    # go quiet.  (A "half-alive" node: status endpoint up, trainer stuck.)
    probe_only: Dict[str, Optional[tuple]] = field(default_factory=dict)

    # Injected deviations.
    slow: List[SlowProfile] = field(default_factory=list)

    # Prefetch hypothesis: how many rounds ahead data can be loaded. 0 means
    # strictly synchronous (fetch every round just-in-time).
    prefetch_depth: int = 0

    def worker_ids(self) -> List[str]:
        return [f"w{i:02d}" for i in range(self.workers)]

    def profile_for(self, worker: str) -> Optional[SlowProfile]:
        for p in self.slow:
            if p.worker == worker:
                return p
        return None
