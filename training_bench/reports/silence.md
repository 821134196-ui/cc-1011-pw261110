# Bench run — silence

## Scenario

- workers: 6, rounds: 30, seed: 21
- prefetch_depth: 0
- injected clock spread: ±400 ms; probe jitter σ = 0.4 ms
- injected: **w01** compute +120 ms (all rounds)
- silent (no events at all): **w03** rounds 8–15
- probe-only (status up, work unlogged): **w05** rounds 20–27

## Clock alignment

Cross-worker comparisons are only valid after removing per-worker offsets, which are estimated from probe samples. The residual column bounds how finely two arrivals can be ranked.

| worker | offset | residual (±) | probes | usable |
|---|---|---|---|---|
| w00 | +144.0 ms | ±0.51 ms | 30 | yes |
| w01 | -287.0 ms | ±0.70 ms | 30 | yes |
| w02 | -8.0 ms | ±0.66 ms | 30 | yes |
| w03 | -363.0 ms | ±0.48 ms | 22 | yes |
| w04 | +126.1 ms | ±0.53 ms | 30 | yes |
| w05 | -396.0 ms | ±0.61 ms | 30 | yes |

> The injected offsets are hidden from the analyser; only probe samples are used.

## Rounds

| round | duration | verdict | confidence | critical worker | peer excess |
|---|---|---|---|---|---|
| 0 | 371.4ms | compute | evidence-backed | w01 | 123.3ms |
| 1 | 357.5ms | compute | evidence-backed | w01 | 121.8ms |
| 2 | 344.4ms | compute | evidence-backed | w01 | 95.0ms |
| 3 | 367.3ms | compute | evidence-backed | w01 | 123.9ms |
| 4 | 365.3ms | compute | evidence-backed | w01 | 140.6ms |
| 5 | 355.8ms | compute | evidence-backed | w01 | 117.3ms |
| 6 | 335.3ms | compute | evidence-backed | w01 | 99.1ms |
| 7 | 363.2ms | compute | evidence-backed | w01 | 129.4ms |
| 8 | 712.6ms | barrier | weak | w01 | 121.4ms |
| 9 | 703.8ms | barrier | weak | w01 | 107.6ms |
| 10 | 704.0ms | barrier | weak | w01 | 99.7ms |
| 11 | 691.5ms | barrier | weak | w01 | 105.3ms |
| 12 | 711.7ms | barrier | weak | w01 | 118.0ms |
| 13 | 708.2ms | barrier | weak | w01 | 110.3ms |
| 14 | 729.5ms | barrier | weak | w01 | 131.1ms |
| 15 | 719.0ms | barrier | weak | w01 | 122.4ms |
| 16 | 351.7ms | compute | evidence-backed | w01 | 120.0ms |
| 17 | 352.1ms | compute | evidence-backed | w01 | 104.9ms |
| 18 | 331.8ms | compute | evidence-backed | w01 | 92.7ms |
| 19 | 357.7ms | compute | evidence-backed | w01 | 115.7ms |
| 20 | 737.2ms | barrier | weak | w01 | 140.3ms |
| 21 | 717.4ms | barrier | weak | w01 | 129.1ms |
| 22 | 733.4ms | barrier | weak | w01 | 128.5ms |
| 23 | 708.8ms | barrier | weak | w01 | 111.6ms |
| 24 | 710.3ms | barrier | weak | w01 | 102.4ms |
| 25 | 716.0ms | barrier | weak | w01 | 125.8ms |
| 26 | 738.9ms | barrier | weak | w01 | 139.5ms |
| 27 | 731.5ms | barrier | weak | w01 | 129.6ms |
| 28 | 369.1ms | compute | evidence-backed | w01 | 121.8ms |
| 29 | 374.0ms | compute | evidence-backed | w01 | 126.6ms |

Verdicts: {'compute': 14, 'barrier': 16}

Confidence: {'evidence-backed': 14, 'weak': 16}

## What the log supports, and what it does not

The sections below quote the evidence each evidence-backed verdict rests on. Rounds whose verdict is `unknown` are kept explicitly: a silent node or a barrier tie is a fact about the *observation*, not about the training job.

### Round 0 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 134.2ms above the peer median (13.9 sigma); peer-excess 123.3ms

**Evidence**

- `[w01 r0] stage_gap: ready -> arrive (critical worker) = 371.4ms`
- `[w01 r0] peer_compare: compute exceeds peer median by (13.9 sigma) = 134.2ms`

### Round 1 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 118.2ms above the peer median (12.2 sigma); peer-excess 121.8ms

**Evidence**

- `[w01 r1] stage_gap: ready -> arrive (critical worker) = 356.9ms`
- `[w01 r1] peer_compare: compute exceeds peer median by (12.2 sigma) = 118.2ms`

### Round 2 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 109.7ms above the peer median (11.3 sigma); peer-excess 95.0ms

**Evidence**

- `[w01 r2] stage_gap: ready -> arrive (critical worker) = 343.0ms`
- `[w01 r2] peer_compare: compute exceeds peer median by (11.3 sigma) = 109.7ms`

### Round 3 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 130.4ms above the peer median (13.5 sigma); peer-excess 123.9ms

**Evidence**

- `[w01 r3] stage_gap: ready -> arrive (critical worker) = 368.1ms`
- `[w01 r3] peer_compare: compute exceeds peer median by (13.5 sigma) = 130.4ms`

### Round 4 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 121.2ms above the peer median (12.5 sigma); peer-excess 140.6ms

**Evidence**

- `[w01 r4] stage_gap: ready -> arrive (critical worker) = 366.1ms`
- `[w01 r4] peer_compare: compute exceeds peer median by (12.5 sigma) = 121.2ms`

### Round 5 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 113.1ms above the peer median (11.7 sigma); peer-excess 117.3ms

**Evidence**

- `[w01 r5] stage_gap: ready -> arrive (critical worker) = 355.8ms`
- `[w01 r5] peer_compare: compute exceeds peer median by (11.7 sigma) = 113.1ms`

### Round 6 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 98.7ms above the peer median (10.2 sigma); peer-excess 99.1ms

**Evidence**

- `[w01 r6] stage_gap: ready -> arrive (critical worker) = 334.5ms`
- `[w01 r6] peer_compare: compute exceeds peer median by (10.2 sigma) = 98.7ms`

### Round 7 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 133.9ms above the peer median (13.8 sigma); peer-excess 129.4ms

**Evidence**

- `[w01 r7] stage_gap: ready -> arrive (critical worker) = 363.9ms`
- `[w01 r7] peer_compare: compute exceeds peer median by (13.8 sigma) = 133.9ms`

### Round 8 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.4ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r8] stage_gap: ready -> arrive (critical worker) = 352.2ms`
- `[coordinator r8] barrier: release later than last visible arrival = 360.4ms`
- `[w01 r8] peer_compare: compute exceeds peer median by (13.0 sigma) = 125.8ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 9 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.7ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r9] stage_gap: ready -> arrive (critical worker) = 345.6ms`
- `[coordinator r9] barrier: release later than last visible arrival = 359.7ms`
- `[w01 r9] peer_compare: compute exceeds peer median by (12.2 sigma) = 117.7ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 10 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.8ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r10] stage_gap: ready -> arrive (critical worker) = 344.4ms`
- `[coordinator r10] barrier: release later than last visible arrival = 359.8ms`
- `[w01 r10] peer_compare: compute exceeds peer median by (10.9 sigma) = 105.6ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 11 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.9ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r11] stage_gap: ready -> arrive (critical worker) = 330.8ms`
- `[coordinator r11] barrier: release later than last visible arrival = 360.9ms`
- `[w01 r11] peer_compare: compute exceeds peer median by (12.1 sigma) = 117.1ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 12 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.8ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r12] stage_gap: ready -> arrive (critical worker) = 352.2ms`
- `[coordinator r12] barrier: release later than last visible arrival = 359.8ms`
- `[w01 r12] peer_compare: compute exceeds peer median by (13.3 sigma) = 128.4ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 13 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.5ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r13] stage_gap: ready -> arrive (critical worker) = 349.6ms`
- `[coordinator r13] barrier: release later than last visible arrival = 359.5ms`
- `[w01 r13] peer_compare: compute exceeds peer median by (12.0 sigma) = 116.4ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 14 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.4ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r14] stage_gap: ready -> arrive (critical worker) = 369.4ms`
- `[coordinator r14] barrier: release later than last visible arrival = 360.4ms`
- `[w01 r14] peer_compare: compute exceeds peer median by (12.9 sigma) = 124.9ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 15 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.8ms after the last visible arrival; the coordinator was waiting on w03, whose progress is not in this log

**Evidence**

- `[w01 r15] stage_gap: ready -> arrive (critical worker) = 358.4ms`
- `[coordinator r15] barrier: release later than last visible arrival = 360.8ms`
- `[w01 r15] peer_compare: compute exceeds peer median by (13.7 sigma) = 132.3ms`

**Not decided by this log**

- w03: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w03 worker's own stage costs are unmeasured

### Round 16 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 115.8ms above the peer median (12.0 sigma); peer-excess 120.0ms

**Evidence**

- `[w01 r16] stage_gap: ready -> arrive (critical worker) = 350.1ms`
- `[w01 r16] peer_compare: compute exceeds peer median by (12.0 sigma) = 115.8ms`

### Round 17 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 110.0ms above the peer median (11.4 sigma); peer-excess 104.9ms

**Evidence**

- `[w01 r17] stage_gap: ready -> arrive (critical worker) = 351.1ms`
- `[w01 r17] peer_compare: compute exceeds peer median by (11.4 sigma) = 110.0ms`

### Round 18 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 87.5ms above the peer median (9.0 sigma); peer-excess 92.7ms

**Evidence**

- `[w01 r18] stage_gap: ready -> arrive (critical worker) = 332.3ms`
- `[w01 r18] peer_compare: compute exceeds peer median by (9.0 sigma) = 87.5ms`

### Round 19 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 118.2ms above the peer median (12.2 sigma); peer-excess 115.7ms

**Evidence**

- `[w01 r19] stage_gap: ready -> arrive (critical worker) = 358.2ms`
- `[w01 r19] peer_compare: compute exceeds peer median by (12.2 sigma) = 118.2ms`

### Round 20 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.6ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r20] stage_gap: ready -> arrive (critical worker) = 377.4ms`
- `[coordinator r20] barrier: release later than last visible arrival = 359.6ms`
- `[w01 r20] peer_compare: compute exceeds peer median by (14.9 sigma) = 144.3ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 21 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.7ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r21] stage_gap: ready -> arrive (critical worker) = 359.3ms`
- `[coordinator r21] barrier: release later than last visible arrival = 359.7ms`
- `[w01 r21] peer_compare: compute exceeds peer median by (11.8 sigma) = 114.0ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 22 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.5ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r22] stage_gap: ready -> arrive (critical worker) = 373.6ms`
- `[coordinator r22] barrier: release later than last visible arrival = 359.5ms`
- `[w01 r22] peer_compare: compute exceeds peer median by (13.0 sigma) = 126.2ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 23 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.1ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r23] stage_gap: ready -> arrive (critical worker) = 347.9ms`
- `[coordinator r23] barrier: release later than last visible arrival = 360.1ms`
- `[w01 r23] peer_compare: compute exceeds peer median by (11.1 sigma) = 107.1ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 24 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.4ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r24] stage_gap: ready -> arrive (critical worker) = 350.4ms`
- `[coordinator r24] barrier: release later than last visible arrival = 360.4ms`
- `[w01 r24] peer_compare: compute exceeds peer median by (9.9 sigma) = 95.9ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 25 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.4ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r25] stage_gap: ready -> arrive (critical worker) = 356.2ms`
- `[coordinator r25] barrier: release later than last visible arrival = 360.4ms`
- `[w01 r25] peer_compare: compute exceeds peer median by (11.9 sigma) = 115.3ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 26 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.8ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r26] stage_gap: ready -> arrive (critical worker) = 379.9ms`
- `[coordinator r26] barrier: release later than last visible arrival = 359.8ms`
- `[w01 r26] peer_compare: compute exceeds peer median by (14.4 sigma) = 138.9ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 27 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.1ms after the last visible arrival; the coordinator was waiting on w05, whose progress is not in this log

**Evidence**

- `[w01 r27] stage_gap: ready -> arrive (critical worker) = 371.1ms`
- `[coordinator r27] barrier: release later than last visible arrival = 360.1ms`
- `[w01 r27] peer_compare: compute exceeds peer median by (12.6 sigma) = 122.1ms`

**Not decided by this log**

- w05: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- w01's compute stage is above peers, but the round ended on a timeout; that is a candidate, not the round's cause
- the w05 worker's own stage costs are unmeasured

### Round 28 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 127.5ms above the peer median (13.2 sigma); peer-excess 121.8ms

**Evidence**

- `[w01 r28] stage_gap: ready -> arrive (critical worker) = 369.4ms`
- `[w01 r28] peer_compare: compute exceeds peer median by (13.2 sigma) = 127.5ms`

### Round 29 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w01 arrives last; its compute stage is 118.5ms above the peer median (12.2 sigma); peer-excess 126.6ms

**Evidence**

- `[w01 r29] stage_gap: ready -> arrive (critical worker) = 374.9ms`
- `[w01 r29] peer_compare: compute exceeds peer median by (12.2 sigma) = 118.5ms`

## Oracle cross-check (ground truth, for auditing the analyser)

This table compares the analyser's evidence-backed verdicts with the simulator's injected facts. It is a test of the analyser, not an input to it.

| round | injected cause | analyser | match |
|---|---|---|---|
| 0 | healthy | compute (evidence-backed) | **no** |
| 1 | healthy | compute (evidence-backed) | **no** |
| 2 | healthy | compute (evidence-backed) | **no** |
| 3 | healthy | compute (evidence-backed) | **no** |
| 4 | healthy | compute (evidence-backed) | **no** |
| 5 | healthy | compute (evidence-backed) | **no** |
| 6 | healthy | compute (evidence-backed) | **no** |
| 7 | healthy | compute (evidence-backed) | **no** |
| 8 | silent w03 | barrier (weak) | yes |
| 9 | silent w03 | barrier (weak) | yes |
| 10 | silent w03 | barrier (weak) | yes |
| 11 | silent w03 | barrier (weak) | yes |
| 12 | silent w03 | barrier (weak) | yes |
| 13 | silent w03 | barrier (weak) | yes |
| 14 | silent w03 | barrier (weak) | yes |
| 15 | silent w03 | barrier (weak) | yes |
| 16 | healthy | compute (evidence-backed) | **no** |
| 17 | healthy | compute (evidence-backed) | **no** |
| 18 | healthy | compute (evidence-backed) | **no** |
| 19 | healthy | compute (evidence-backed) | **no** |
| 20 | probe-only w05 | barrier (weak) | yes |
| 21 | probe-only w05 | barrier (weak) | yes |
| 22 | probe-only w05 | barrier (weak) | yes |
| 23 | probe-only w05 | barrier (weak) | yes |
| 24 | probe-only w05 | barrier (weak) | yes |
| 25 | probe-only w05 | barrier (weak) | yes |
| 26 | probe-only w05 | barrier (weak) | yes |
| 27 | probe-only w05 | barrier (weak) | yes |
| 28 | healthy | compute (evidence-backed) | **no** |
| 29 | healthy | compute (evidence-backed) | **no** |

`no*` means the analyser declined to claim a cause (unknown/weak) where a cause existed; that is a recall miss, not a wrong answer. An evidence-backed `no` would be a false claim — the bench treats those as failures.
