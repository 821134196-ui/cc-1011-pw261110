"""Stage names — the vocabulary a worker emits.

A worker's timeline within one round is conceptually:

    ready          -- begin the round's data fetch
    fetch_done     -- data in hand (wait: data path)
    compute_done   -- gradients computed (pass: compute)
    wait_start     -- optional: waiting for a peer / collective to land
    wait_done

plus barrier events, which the coordinator records:

    arrive         -- worker reached the barrier (worker-local clock)
    release        -- coordinator released the barrier (coordinator clock)

and a sampling stage shared by all workers/rounds:

    probe          -- offset + liveness sample, round = -1

Stage names are *diagnostic categories*, not promises that a worker emits a
clean pre/post pair.  A worker that is "stuck in compute" emits the previous
round's `compute_done` only after it unblocks, which is exactly the kind of
observation the analyser must be able to interpret (or refuse to interpret).
"""

from __future__ import annotations

WORK_STAGES = ("fetch_done", "compute_done", "wait_done")
BARRIER_STAGES = ("arrive", "release")
PROBE_STAGE = "probe"

ALL_STAGES = WORK_STAGES + BARRIER_STAGES + (PROBE_STAGE,)


def is_worker_event(ev: dict) -> bool:
    return ev.get("worker") not in (None, "__run__") and ev.get("phase") != "run"
