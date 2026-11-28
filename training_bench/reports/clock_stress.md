# Bench run — clock_stress

## Scenario

- workers: 5, rounds: 16, seed: 31
- prefetch_depth: 0
- injected clock spread: ±1500 ms; probe jitter σ = 1.5 ms
- injected: **w03** fetch +120 ms (all rounds)

## Clock alignment

Cross-worker comparisons are only valid after removing per-worker offsets, which are estimated from probe samples. The residual column bounds how finely two arrivals can be ranked.

| worker | offset | residual (±) | probes | usable |
|---|---|---|---|---|
| w00 | -211.6 ms | ±2.36 ms | 16 | yes |
| w01 | +310.3 ms | ±2.18 ms | 16 | yes |
| w02 | -1118.8 ms | ±2.31 ms | 16 | yes |
| w03 | +752.6 ms | ±2.67 ms | 16 | yes |
| w04 | +1013.0 ms | ±2.52 ms | 16 | yes |

> The injected offsets are hidden from the analyser; only probe samples are used.

## Rounds

| round | duration | verdict | confidence | critical worker | peer excess |
|---|---|---|---|---|---|
| 0 | 345.9ms | data_path | evidence-backed | w03 | 113.1ms |
| 1 | 353.6ms | data_path | evidence-backed | w03 | 106.2ms |
| 2 | 355.1ms | data_path | evidence-backed | w03 | 125.7ms |
| 3 | 342.8ms | data_path | evidence-backed | w03 | 90.1ms |
| 4 | 361.7ms | data_path | evidence-backed | w03 | 120.6ms |
| 5 | 356.6ms | data_path | evidence-backed | w03 | 107.5ms |
| 6 | 346.6ms | data_path | evidence-backed | w03 | 102.6ms |
| 7 | 359.0ms | data_path | evidence-backed | w03 | 114.1ms |
| 8 | 365.6ms | data_path | evidence-backed | w03 | 127.4ms |
| 9 | 339.9ms | data_path | evidence-backed | w03 | 92.2ms |
| 10 | 352.4ms | data_path | evidence-backed | w03 | 106.3ms |
| 11 | 366.0ms | data_path | evidence-backed | w03 | 125.7ms |
| 12 | 364.7ms | data_path | evidence-backed | w03 | 123.3ms |
| 13 | 359.5ms | data_path | evidence-backed | w03 | 124.2ms |
| 14 | 334.6ms | data_path | evidence-backed | w03 | 91.8ms |
| 15 | 365.1ms | data_path | evidence-backed | w03 | 119.6ms |

Verdicts: {'data_path': 16}

Confidence: {'evidence-backed': 16}

## What the log supports, and what it does not

The sections below quote the evidence each evidence-backed verdict rests on. Rounds whose verdict is `unknown` are kept explicitly: a silent node or a barrier tie is a fact about the *observation*, not about the training job.

### Round 0 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 121.1ms above the peer median (15.6 sigma); peer-excess 113.1ms

**Evidence**

- `[w03 r0] stage_gap: ready -> arrive (critical worker) = 345.9ms`
- `[w03 r0] peer_compare: fetch exceeds peer median by (15.6 sigma) = 121.1ms`

### Round 1 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 111.7ms above the peer median (14.4 sigma); peer-excess 106.2ms

**Evidence**

- `[w03 r1] stage_gap: ready -> arrive (critical worker) = 352.1ms`
- `[w03 r1] peer_compare: fetch exceeds peer median by (14.4 sigma) = 111.7ms`

### Round 2 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 122.9ms above the peer median (15.8 sigma); peer-excess 125.7ms

**Evidence**

- `[w03 r2] stage_gap: ready -> arrive (critical worker) = 356.0ms`
- `[w03 r2] peer_compare: fetch exceeds peer median by (15.8 sigma) = 122.9ms`

### Round 3 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 112.6ms above the peer median (14.5 sigma); peer-excess 90.1ms

**Evidence**

- `[w03 r3] stage_gap: ready -> arrive (critical worker) = 339.5ms`
- `[w03 r3] peer_compare: fetch exceeds peer median by (14.5 sigma) = 112.6ms`

### Round 4 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 114.7ms above the peer median (14.8 sigma); peer-excess 120.6ms

**Evidence**

- `[w03 r4] stage_gap: ready -> arrive (critical worker) = 359.3ms`
- `[w03 r4] peer_compare: fetch exceeds peer median by (14.8 sigma) = 114.7ms`

### Round 5 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 114.2ms above the peer median (14.7 sigma); peer-excess 107.5ms

**Evidence**

- `[w03 r5] stage_gap: ready -> arrive (critical worker) = 356.3ms`
- `[w03 r5] peer_compare: fetch exceeds peer median by (14.7 sigma) = 114.2ms`

### Round 6 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 109.2ms above the peer median (14.0 sigma); peer-excess 102.6ms

**Evidence**

- `[w03 r6] stage_gap: ready -> arrive (critical worker) = 344.0ms`
- `[w03 r6] peer_compare: fetch exceeds peer median by (14.0 sigma) = 109.2ms`

### Round 7 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 117.5ms above the peer median (15.1 sigma); peer-excess 114.1ms

**Evidence**

- `[w03 r7] stage_gap: ready -> arrive (critical worker) = 357.6ms`
- `[w03 r7] peer_compare: fetch exceeds peer median by (15.1 sigma) = 117.5ms`

### Round 8 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 113.6ms above the peer median (14.6 sigma); peer-excess 127.4ms

**Evidence**

- `[w03 r8] stage_gap: ready -> arrive (critical worker) = 366.8ms`
- `[w03 r8] peer_compare: fetch exceeds peer median by (14.6 sigma) = 113.6ms`

### Round 9 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 87.3ms above the peer median (11.2 sigma); peer-excess 92.2ms

**Evidence**

- `[w03 r9] stage_gap: ready -> arrive (critical worker) = 338.3ms`
- `[w03 r9] peer_compare: fetch exceeds peer median by (11.2 sigma) = 87.3ms`

### Round 10 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 108.4ms above the peer median (13.9 sigma); peer-excess 106.3ms

**Evidence**

- `[w03 r10] stage_gap: ready -> arrive (critical worker) = 349.8ms`
- `[w03 r10] peer_compare: fetch exceeds peer median by (13.9 sigma) = 108.4ms`

### Round 11 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 120.8ms above the peer median (15.5 sigma); peer-excess 125.7ms

**Evidence**

- `[w03 r11] stage_gap: ready -> arrive (critical worker) = 363.0ms`
- `[w03 r11] peer_compare: fetch exceeds peer median by (15.5 sigma) = 120.8ms`

### Round 12 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 131.4ms above the peer median (16.9 sigma); peer-excess 123.3ms

**Evidence**

- `[w03 r12] stage_gap: ready -> arrive (critical worker) = 361.7ms`
- `[w03 r12] peer_compare: fetch exceeds peer median by (16.9 sigma) = 131.4ms`

### Round 13 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 131.0ms above the peer median (16.9 sigma); peer-excess 124.2ms

**Evidence**

- `[w03 r13] stage_gap: ready -> arrive (critical worker) = 358.9ms`
- `[w03 r13] peer_compare: fetch exceeds peer median by (16.9 sigma) = 131.0ms`

### Round 14 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 99.7ms above the peer median (12.8 sigma); peer-excess 91.8ms

**Evidence**

- `[w03 r14] stage_gap: ready -> arrive (critical worker) = 338.6ms`
- `[w03 r14] peer_compare: fetch exceeds peer median by (12.8 sigma) = 99.7ms`

### Round 15 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w03 arrives last; its fetch stage is 117.1ms above the peer median (15.1 sigma); peer-excess 119.6ms

**Evidence**

- `[w03 r15] stage_gap: ready -> arrive (critical worker) = 361.4ms`
- `[w03 r15] peer_compare: fetch exceeds peer median by (15.1 sigma) = 117.1ms`

## Oracle cross-check (ground truth, for auditing the analyser)

This table compares the analyser's evidence-backed verdicts with the simulator's injected facts. It is a test of the analyser, not an input to it.

| round | injected cause | analyser | match |
|---|---|---|---|
| 0 | healthy | data_path (evidence-backed) | **no** |
| 1 | healthy | data_path (evidence-backed) | **no** |
| 2 | healthy | data_path (evidence-backed) | **no** |
| 3 | healthy | data_path (evidence-backed) | **no** |
| 4 | healthy | data_path (evidence-backed) | **no** |
| 5 | healthy | data_path (evidence-backed) | **no** |
| 6 | healthy | data_path (evidence-backed) | **no** |
| 7 | healthy | data_path (evidence-backed) | **no** |
| 8 | healthy | data_path (evidence-backed) | **no** |
| 9 | healthy | data_path (evidence-backed) | **no** |
| 10 | healthy | data_path (evidence-backed) | **no** |
| 11 | healthy | data_path (evidence-backed) | **no** |
| 12 | healthy | data_path (evidence-backed) | **no** |
| 13 | healthy | data_path (evidence-backed) | **no** |
| 14 | healthy | data_path (evidence-backed) | **no** |
| 15 | healthy | data_path (evidence-backed) | **no** |

`no*` means the analyser declined to claim a cause (unknown/weak) where a cause existed; that is a recall miss, not a wrong answer. An evidence-backed `no` would be a false claim — the bench treats those as failures.
