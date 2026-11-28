# Bench run — prefetch_reality

## Scenario

- workers: 6, rounds: 24, seed: 41
- prefetch_depth: 0
- injected clock spread: ±400 ms; probe jitter σ = 0.4 ms
- injected: **w01** fetch +100 ms (rounds 0–9)
- injected: **w02** compute +110 ms (rounds 10–17)
- silent (no events at all): **w04** rounds 18–23

## Clock alignment

Cross-worker comparisons are only valid after removing per-worker offsets, which are estimated from probe samples. The residual column bounds how finely two arrivals can be ranked.

| worker | offset | residual (±) | probes | usable |
|---|---|---|---|---|
| w00 | +143.9 ms | ±0.45 ms | 24 | yes |
| w01 | -286.9 ms | ±0.46 ms | 24 | yes |
| w02 | -8.1 ms | ±0.44 ms | 24 | yes |
| w03 | -363.1 ms | ±0.49 ms | 24 | yes |
| w04 | +126.0 ms | ±0.73 ms | 18 | yes |
| w05 | -396.0 ms | ±0.52 ms | 24 | yes |

> The injected offsets are hidden from the analyser; only probe samples are used.

## Rounds

| round | duration | verdict | confidence | critical worker | peer excess |
|---|---|---|---|---|---|
| 0 | 367.4ms | data_path | evidence-backed | w01 | 128.1ms |
| 1 | 424.7ms | data_path | evidence-backed | w01 | 188.2ms |
| 2 | 517.2ms | data_path | evidence-backed | w01 | 278.4ms |
| 3 | 600.8ms | data_path | evidence-backed | w01 | 371.6ms |
| 4 | 684.6ms | data_path | evidence-backed | w01 | 440.0ms |
| 5 | 803.0ms | data_path | evidence-backed | w01 | 566.5ms |
| 6 | 876.7ms | data_path | evidence-backed | w01 | 637.2ms |
| 7 | 958.4ms | data_path | evidence-backed | w01 | 717.7ms |
| 8 | 1055.9ms | data_path | evidence-backed | w01 | 820.3ms |
| 9 | 1136.6ms | data_path | evidence-backed | w01 | 894.2ms |
| 10 | 349.8ms | compute | evidence-backed | w02 | 109.1ms |
| 11 | 325.1ms | compute | evidence-backed | w02 | 91.1ms |
| 12 | 353.8ms | compute | weak | w02 | 109.3ms |
| 13 | 357.5ms | compute | evidence-backed | w02 | 113.1ms |
| 14 | 345.2ms | compute | evidence-backed | w02 | 89.1ms |
| 15 | 363.6ms | compute | evidence-backed | w02 | 139.5ms |
| 16 | 342.6ms | compute | weak | w02 | 96.7ms |
| 17 | 346.3ms | compute | evidence-backed | w02 | 106.4ms |
| 18 | 608.9ms | barrier | weak | w02 | 15.8ms |
| 19 | 618.1ms | barrier | weak | w01 | 17.3ms |
| 20 | 620.9ms | barrier | weak | w01 | 25.9ms |
| 21 | 625.5ms | barrier | weak | w03 | 34.5ms |
| 22 | 615.1ms | barrier | weak | w05 | 20.1ms |
| 23 | 616.5ms | barrier | weak | w01 | 19.0ms |

Verdicts: {'data_path': 10, 'compute': 8, 'barrier': 6}

Confidence: {'evidence-backed': 16, 'weak': 8}

## What the log supports, and what it does not

The sections below quote the evidence each evidence-backed verdict rests on. Rounds whose verdict is `unknown` are kept explicitly: a silent node or a barrier tie is a fact about the *observation*, not about the training job.

### Round 0 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 125.9ms above the peer median (15.7 sigma); peer-excess 128.1ms

**Evidence**

- `[w01 r0] stage_gap: ready -> arrive (critical worker) = 367.0ms`
- `[w01 r0] peer_compare: fetch exceeds peer median by (15.7 sigma) = 125.9ms`

### Round 1 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 191.7ms above the peer median (23.9 sigma); peer-excess 188.2ms

**Evidence**

- `[w01 r1] stage_gap: ready -> arrive (critical worker) = 424.4ms`
- `[w01 r1] peer_compare: fetch exceeds peer median by (23.9 sigma) = 191.7ms`

### Round 2 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 275.4ms above the peer median (34.3 sigma); peer-excess 278.4ms

**Evidence**

- `[w01 r2] stage_gap: ready -> arrive (critical worker) = 517.1ms`
- `[w01 r2] peer_compare: fetch exceeds peer median by (34.3 sigma) = 275.4ms`

### Round 3 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 368.3ms above the peer median (45.9 sigma); peer-excess 371.6ms

**Evidence**

- `[w01 r3] stage_gap: ready -> arrive (critical worker) = 600.5ms`
- `[w01 r3] peer_compare: fetch exceeds peer median by (45.9 sigma) = 368.3ms`

### Round 4 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 455.5ms above the peer median (56.7 sigma); peer-excess 440.0ms

**Evidence**

- `[w01 r4] stage_gap: ready -> arrive (critical worker) = 684.8ms`
- `[w01 r4] peer_compare: fetch exceeds peer median by (56.7 sigma) = 455.5ms`

### Round 5 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 555.2ms above the peer median (69.1 sigma); peer-excess 566.5ms

**Evidence**

- `[w01 r5] stage_gap: ready -> arrive (critical worker) = 803.3ms`
- `[w01 r5] peer_compare: fetch exceeds peer median by (69.1 sigma) = 555.2ms`

### Round 6 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 643.0ms above the peer median (80.0 sigma); peer-excess 637.2ms

**Evidence**

- `[w01 r6] stage_gap: ready -> arrive (critical worker) = 877.9ms`
- `[w01 r6] peer_compare: fetch exceeds peer median by (80.0 sigma) = 643.0ms`

### Round 7 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 729.1ms above the peer median (90.8 sigma); peer-excess 717.7ms

**Evidence**

- `[w01 r7] stage_gap: ready -> arrive (critical worker) = 958.3ms`
- `[w01 r7] peer_compare: fetch exceeds peer median by (90.8 sigma) = 729.1ms`

### Round 8 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 827.8ms above the peer median (103.1 sigma); peer-excess 820.3ms

**Evidence**

- `[w01 r8] stage_gap: ready -> arrive (critical worker) = 1056.6ms`
- `[w01 r8] peer_compare: fetch exceeds peer median by (103.1 sigma) = 827.8ms`

### Round 9 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 912.8ms above the peer median (113.6 sigma); peer-excess 894.2ms

**Evidence**

- `[w01 r9] stage_gap: ready -> arrive (critical worker) = 1136.9ms`
- `[w01 r9] peer_compare: fetch exceeds peer median by (113.6 sigma) = 912.8ms`

### Round 10 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 106.5ms above the peer median (11.9 sigma); peer-excess 109.1ms

**Evidence**

- `[w02 r10] stage_gap: ready -> arrive (critical worker) = 350.6ms`
- `[w02 r10] peer_compare: compute exceeds peer median by (11.9 sigma) = 106.5ms`

### Round 11 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 104.7ms above the peer median (11.6 sigma); peer-excess 91.1ms

**Evidence**

- `[w02 r11] stage_gap: ready -> arrive (critical worker) = 325.2ms`
- `[w02 r11] peer_compare: compute exceeds peer median by (11.6 sigma) = 104.7ms`

### Round 12 — compute (weak)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 109.1ms above the peer median (12.1 sigma); peer-excess 109.3ms

**Evidence**

- `[w02 r12] stage_gap: ready -> arrive (critical worker) = 354.4ms`
- `[w02 r12] peer_compare: compute exceeds peer median by (12.1 sigma) = 109.1ms`

### Round 13 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 109.0ms above the peer median (12.1 sigma); peer-excess 113.1ms

**Evidence**

- `[w02 r13] stage_gap: ready -> arrive (critical worker) = 357.1ms`
- `[w02 r13] peer_compare: compute exceeds peer median by (12.1 sigma) = 109.0ms`

### Round 14 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 107.9ms above the peer median (12.0 sigma); peer-excess 89.1ms

**Evidence**

- `[w02 r14] stage_gap: ready -> arrive (critical worker) = 344.7ms`
- `[w02 r14] peer_compare: compute exceeds peer median by (12.0 sigma) = 107.9ms`

### Round 15 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 139.9ms above the peer median (15.6 sigma); peer-excess 139.5ms

**Evidence**

- `[w02 r15] stage_gap: ready -> arrive (critical worker) = 364.0ms`
- `[w02 r15] peer_compare: compute exceeds peer median by (15.6 sigma) = 139.9ms`

### Round 16 — compute (weak)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 105.6ms above the peer median (11.8 sigma); peer-excess 96.7ms

**Evidence**

- `[w02 r16] stage_gap: ready -> arrive (critical worker) = 342.6ms`
- `[w02 r16] peer_compare: compute exceeds peer median by (11.8 sigma) = 105.6ms`

### Round 17 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 114.3ms above the peer median (12.7 sigma); peer-excess 106.4ms

**Evidence**

- `[w02 r17] stage_gap: ready -> arrive (critical worker) = 347.0ms`
- `[w02 r17] peer_compare: compute exceeds peer median by (12.7 sigma) = 114.3ms`

### Round 18 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.6ms after the last visible arrival; the coordinator was waiting on w04, whose progress is not in this log

**Evidence**

- `[w02 r18] stage_gap: ready -> arrive (critical worker) = 248.3ms`
- `[coordinator r18] barrier: release later than last visible arrival = 359.6ms`

**Not decided by this log**

- w04: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- the w04 worker's own stage costs are unmeasured

### Round 19 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.7ms after the last visible arrival; the coordinator was waiting on w04, whose progress is not in this log

**Evidence**

- `[w01 r19] stage_gap: ready -> arrive (critical worker) = 257.9ms`
- `[coordinator r19] barrier: release later than last visible arrival = 360.7ms`

**Not decided by this log**

- w04: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- the w04 worker's own stage costs are unmeasured

### Round 20 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.7ms after the last visible arrival; the coordinator was waiting on w04, whose progress is not in this log

**Evidence**

- `[w01 r20] stage_gap: ready -> arrive (critical worker) = 260.9ms`
- `[coordinator r20] barrier: release later than last visible arrival = 359.7ms`

**Not decided by this log**

- w04: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- the w04 worker's own stage costs are unmeasured

### Round 21 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.0ms after the last visible arrival; the coordinator was waiting on w04, whose progress is not in this log

**Evidence**

- `[w03 r21] stage_gap: ready -> arrive (critical worker) = 265.8ms`
- `[coordinator r21] barrier: release later than last visible arrival = 360.0ms`

**Not decided by this log**

- w04: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- the w04 worker's own stage costs are unmeasured

### Round 22 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 360.2ms after the last visible arrival; the coordinator was waiting on w04, whose progress is not in this log

**Evidence**

- `[w05 r22] stage_gap: ready -> arrive (critical worker) = 253.5ms`
- `[coordinator r22] barrier: release later than last visible arrival = 360.2ms`

**Not decided by this log**

- w04: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- the w04 worker's own stage costs are unmeasured

### Round 23 — barrier (weak)

_barrier: round released on a timeout for an invisible worker_

round released 359.0ms after the last visible arrival; the coordinator was waiting on w04, whose progress is not in this log

**Evidence**

- `[w01 r23] stage_gap: ready -> arrive (critical worker) = 257.5ms`
- `[coordinator r23] barrier: release later than last visible arrival = 359.0ms`

**Not decided by this log**

- w04: emitted clock probes but no work-stage events this round; it is alive and its clock is known, but its progress and whether it was the straggler are not in this log
- the w04 worker's own stage costs are unmeasured

## Oracle cross-check (ground truth, for auditing the analyser)

This table compares the analyser's evidence-backed verdicts with the simulator's injected facts. It is a test of the analyser, not an input to it.

| round | injected cause | analyser | match |
|---|---|---|---|
| 0 | fetch | data_path (evidence-backed) | yes |
| 1 | fetch | data_path (evidence-backed) | yes |
| 2 | fetch | data_path (evidence-backed) | yes |
| 3 | fetch | data_path (evidence-backed) | yes |
| 4 | fetch | data_path (evidence-backed) | yes |
| 5 | fetch | data_path (evidence-backed) | yes |
| 6 | fetch | data_path (evidence-backed) | yes |
| 7 | fetch | data_path (evidence-backed) | yes |
| 8 | fetch | data_path (evidence-backed) | yes |
| 9 | fetch | data_path (evidence-backed) | yes |
| 10 | compute | compute (evidence-backed) | yes |
| 11 | compute | compute (evidence-backed) | yes |
| 12 | compute | compute (weak) | yes |
| 13 | compute | compute (evidence-backed) | yes |
| 14 | compute | compute (evidence-backed) | yes |
| 15 | compute | compute (evidence-backed) | yes |
| 16 | compute | compute (weak) | yes |
| 17 | compute | compute (evidence-backed) | yes |
| 18 | silent w04 | barrier (weak) | yes |
| 19 | silent w04 | barrier (weak) | yes |
| 20 | silent w04 | barrier (weak) | yes |
| 21 | silent w04 | barrier (weak) | yes |
| 22 | silent w04 | barrier (weak) | yes |
| 23 | silent w04 | barrier (weak) | yes |

`no*` means the analyser declined to claim a cause (unknown/weak) where a cause existed; that is a recall miss, not a wrong answer. An evidence-backed `no` would be a false claim — the bench treats those as failures.
