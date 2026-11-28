# Bench run — three_kinds

## Scenario

- workers: 6, rounds: 30, seed: 11
- prefetch_depth: 0
- injected clock spread: ±400 ms; probe jitter σ = 0.4 ms
- injected: **w01** fetch +90 ms (rounds 0–9)
- injected: **w02** compute +130 ms (rounds 10–19)
- injected: **w04** comm +170 ms (rounds 20–29)

## Clock alignment

Cross-worker comparisons are only valid after removing per-worker offsets, which are estimated from probe samples. The residual column bounds how finely two arrivals can be ranked.

| worker | offset | residual (±) | probes | usable |
|---|---|---|---|---|
| w00 | +144.0 ms | ±0.55 ms | 30 | yes |
| w01 | -287.0 ms | ±0.73 ms | 30 | yes |
| w02 | -8.1 ms | ±0.53 ms | 30 | yes |
| w03 | -363.0 ms | ±0.63 ms | 30 | yes |
| w04 | +125.9 ms | ±0.72 ms | 30 | yes |
| w05 | -396.1 ms | ±0.51 ms | 30 | yes |

> The injected offsets are hidden from the analyser; only probe samples are used.

## Rounds

| round | duration | verdict | confidence | critical worker | peer excess |
|---|---|---|---|---|---|
| 0 | 346.6ms | data_path | evidence-backed | w01 | 114.2ms |
| 1 | 317.6ms | data_path | evidence-backed | w01 | 80.8ms |
| 2 | 307.3ms | data_path | evidence-backed | w01 | 69.4ms |
| 3 | 347.9ms | data_path | evidence-backed | w01 | 112.0ms |
| 4 | 337.1ms | data_path | evidence-backed | w01 | 108.8ms |
| 5 | 333.1ms | data_path | evidence-backed | w01 | 96.7ms |
| 6 | 311.6ms | data_path | weak | w01 | 74.4ms |
| 7 | 340.8ms | data_path | evidence-backed | w01 | 111.6ms |
| 8 | 344.1ms | data_path | evidence-backed | w01 | 123.1ms |
| 9 | 337.8ms | data_path | evidence-backed | w01 | 92.2ms |
| 10 | 378.3ms | compute | evidence-backed | w02 | 135.7ms |
| 11 | 375.2ms | compute | evidence-backed | w02 | 138.3ms |
| 12 | 370.4ms | compute | weak | w02 | 134.7ms |
| 13 | 357.6ms | compute | evidence-backed | w02 | 132.2ms |
| 14 | 385.5ms | compute | evidence-backed | w02 | 139.3ms |
| 15 | 371.2ms | compute | evidence-backed | w02 | 132.1ms |
| 16 | 366.4ms | compute | evidence-backed | w02 | 115.4ms |
| 17 | 374.1ms | compute | evidence-backed | w02 | 128.8ms |
| 18 | 376.6ms | compute | evidence-backed | w02 | 143.4ms |
| 19 | 355.7ms | compute | evidence-backed | w02 | 118.1ms |
| 20 | 411.3ms | comm | evidence-backed | w04 | 168.4ms |
| 21 | 425.3ms | comm | evidence-backed | w04 | 188.6ms |
| 22 | 413.1ms | comm | evidence-backed | w04 | 169.6ms |
| 23 | 394.2ms | comm | evidence-backed | w04 | 156.6ms |
| 24 | 423.5ms | comm | evidence-backed | w04 | 174.8ms |
| 25 | 443.1ms | comm | evidence-backed | w04 | 207.2ms |
| 26 | 409.7ms | comm | evidence-backed | w04 | 170.1ms |
| 27 | 405.5ms | comm | evidence-backed | w04 | 157.0ms |
| 28 | 406.8ms | comm | evidence-backed | w04 | 169.8ms |
| 29 | 409.7ms | comm | evidence-backed | w04 | 181.7ms |

Verdicts: {'data_path': 10, 'compute': 10, 'comm': 10}

Confidence: {'evidence-backed': 28, 'weak': 2}

## What the log supports, and what it does not

The sections below quote the evidence each evidence-backed verdict rests on. Rounds whose verdict is `unknown` are kept explicitly: a silent node or a barrier tie is a fact about the *observation*, not about the training job.

### Round 0 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 105.1ms above the peer median (15.5 sigma); peer-excess 114.2ms

**Evidence**

- `[w01 r0] stage_gap: ready -> arrive (critical worker) = 345.7ms`
- `[w01 r0] peer_compare: fetch exceeds peer median by (15.5 sigma) = 105.1ms`

### Round 1 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 70.4ms above the peer median (10.4 sigma); peer-excess 80.8ms

**Evidence**

- `[w01 r1] stage_gap: ready -> arrive (critical worker) = 318.2ms`
- `[w01 r1] peer_compare: fetch exceeds peer median by (10.4 sigma) = 70.4ms`

### Round 2 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 98.4ms above the peer median (14.5 sigma); peer-excess 69.4ms

**Evidence**

- `[w01 r2] stage_gap: ready -> arrive (critical worker) = 307.5ms`
- `[w01 r2] peer_compare: fetch exceeds peer median by (14.5 sigma) = 98.4ms`

### Round 3 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 116.4ms above the peer median (17.2 sigma); peer-excess 112.0ms

**Evidence**

- `[w01 r3] stage_gap: ready -> arrive (critical worker) = 347.5ms`
- `[w01 r3] peer_compare: fetch exceeds peer median by (17.2 sigma) = 116.4ms`

### Round 4 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 95.5ms above the peer median (14.1 sigma); peer-excess 108.8ms

**Evidence**

- `[w01 r4] stage_gap: ready -> arrive (critical worker) = 336.9ms`
- `[w01 r4] peer_compare: fetch exceeds peer median by (14.1 sigma) = 95.5ms`

### Round 5 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 98.4ms above the peer median (14.5 sigma); peer-excess 96.7ms

**Evidence**

- `[w01 r5] stage_gap: ready -> arrive (critical worker) = 334.5ms`
- `[w01 r5] peer_compare: fetch exceeds peer median by (14.5 sigma) = 98.4ms`

### Round 6 — data_path (weak)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 79.8ms above the peer median (11.8 sigma); peer-excess 74.4ms

**Evidence**

- `[w01 r6] stage_gap: ready -> arrive (critical worker) = 311.8ms`
- `[w01 r6] peer_compare: fetch exceeds peer median by (11.8 sigma) = 79.8ms`

### Round 7 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 96.7ms above the peer median (14.2 sigma); peer-excess 111.6ms

**Evidence**

- `[w01 r7] stage_gap: ready -> arrive (critical worker) = 340.8ms`
- `[w01 r7] peer_compare: fetch exceeds peer median by (14.2 sigma) = 96.7ms`

### Round 8 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 101.8ms above the peer median (15.0 sigma); peer-excess 123.1ms

**Evidence**

- `[w01 r8] stage_gap: ready -> arrive (critical worker) = 345.0ms`
- `[w01 r8] peer_compare: fetch exceeds peer median by (15.0 sigma) = 101.8ms`

### Round 9 — data_path (evidence-backed)

_data path: the critical worker's fetch stage dominates_

w01 arrives last; its fetch stage is 85.1ms above the peer median (12.5 sigma); peer-excess 92.2ms

**Evidence**

- `[w01 r9] stage_gap: ready -> arrive (critical worker) = 337.5ms`
- `[w01 r9] peer_compare: fetch exceeds peer median by (12.5 sigma) = 85.1ms`

### Round 10 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 142.9ms above the peer median (18.2 sigma); peer-excess 135.7ms

**Evidence**

- `[w02 r10] stage_gap: ready -> arrive (critical worker) = 378.7ms`
- `[w02 r10] peer_compare: compute exceeds peer median by (18.2 sigma) = 142.9ms`

### Round 11 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 131.9ms above the peer median (16.8 sigma); peer-excess 138.3ms

**Evidence**

- `[w02 r11] stage_gap: ready -> arrive (critical worker) = 373.7ms`
- `[w02 r11] peer_compare: compute exceeds peer median by (16.8 sigma) = 131.9ms`

### Round 12 — compute (weak)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 122.3ms above the peer median (15.5 sigma); peer-excess 134.7ms

**Evidence**

- `[w02 r12] stage_gap: ready -> arrive (critical worker) = 370.8ms`
- `[w02 r12] peer_compare: compute exceeds peer median by (15.5 sigma) = 122.3ms`

### Round 13 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 131.4ms above the peer median (16.7 sigma); peer-excess 132.2ms

**Evidence**

- `[w02 r13] stage_gap: ready -> arrive (critical worker) = 357.3ms`
- `[w02 r13] peer_compare: compute exceeds peer median by (16.7 sigma) = 131.4ms`

### Round 14 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 126.1ms above the peer median (16.0 sigma); peer-excess 139.3ms

**Evidence**

- `[w02 r14] stage_gap: ready -> arrive (critical worker) = 385.3ms`
- `[w02 r14] peer_compare: compute exceeds peer median by (16.0 sigma) = 126.1ms`

### Round 15 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 138.3ms above the peer median (17.6 sigma); peer-excess 132.1ms

**Evidence**

- `[w02 r15] stage_gap: ready -> arrive (critical worker) = 371.1ms`
- `[w02 r15] peer_compare: compute exceeds peer median by (17.6 sigma) = 138.3ms`

### Round 16 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 123.6ms above the peer median (15.7 sigma); peer-excess 115.4ms

**Evidence**

- `[w02 r16] stage_gap: ready -> arrive (critical worker) = 365.0ms`
- `[w02 r16] peer_compare: compute exceeds peer median by (15.7 sigma) = 123.6ms`

### Round 17 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 128.9ms above the peer median (16.4 sigma); peer-excess 128.8ms

**Evidence**

- `[w02 r17] stage_gap: ready -> arrive (critical worker) = 374.0ms`
- `[w02 r17] peer_compare: compute exceeds peer median by (16.4 sigma) = 128.9ms`

### Round 18 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 143.9ms above the peer median (18.3 sigma); peer-excess 143.4ms

**Evidence**

- `[w02 r18] stage_gap: ready -> arrive (critical worker) = 378.7ms`
- `[w02 r18] peer_compare: compute exceeds peer median by (18.3 sigma) = 143.9ms`

### Round 19 — compute (evidence-backed)

_compute: the critical worker's math stage dominates_

w02 arrives last; its compute stage is 117.5ms above the peer median (14.9 sigma); peer-excess 118.1ms

**Evidence**

- `[w02 r19] stage_gap: ready -> arrive (critical worker) = 357.2ms`
- `[w02 r19] peer_compare: compute exceeds peer median by (14.9 sigma) = 117.5ms`

### Round 20 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 170.3ms above the peer median (170.3 sigma); peer-excess 168.4ms

**Evidence**

- `[w04 r20] stage_gap: ready -> arrive (critical worker) = 411.7ms`
- `[w04 r20] peer_compare: comm exceeds peer median by (170.3 sigma) = 170.3ms`

### Round 21 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 169.5ms above the peer median (169.5 sigma); peer-excess 188.6ms

**Evidence**

- `[w04 r21] stage_gap: ready -> arrive (critical worker) = 425.1ms`
- `[w04 r21] peer_compare: comm exceeds peer median by (169.5 sigma) = 169.5ms`

### Round 22 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 169.5ms above the peer median (169.5 sigma); peer-excess 169.6ms

**Evidence**

- `[w04 r22] stage_gap: ready -> arrive (critical worker) = 413.5ms`
- `[w04 r22] peer_compare: comm exceeds peer median by (169.5 sigma) = 169.5ms`

### Round 23 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 170.2ms above the peer median (170.2 sigma); peer-excess 156.6ms

**Evidence**

- `[w04 r23] stage_gap: ready -> arrive (critical worker) = 395.5ms`
- `[w04 r23] peer_compare: comm exceeds peer median by (170.2 sigma) = 170.2ms`

### Round 24 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 170.4ms above the peer median (170.4 sigma); peer-excess 174.8ms

**Evidence**

- `[w04 r24] stage_gap: ready -> arrive (critical worker) = 424.2ms`
- `[w04 r24] peer_compare: comm exceeds peer median by (170.4 sigma) = 170.4ms`

### Round 25 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 169.5ms above the peer median (169.5 sigma); peer-excess 207.2ms

**Evidence**

- `[w04 r25] stage_gap: ready -> arrive (critical worker) = 443.7ms`
- `[w04 r25] peer_compare: comm exceeds peer median by (169.5 sigma) = 169.5ms`

### Round 26 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 169.4ms above the peer median (169.4 sigma); peer-excess 170.1ms

**Evidence**

- `[w04 r26] stage_gap: ready -> arrive (critical worker) = 409.5ms`
- `[w04 r26] peer_compare: comm exceeds peer median by (169.4 sigma) = 169.4ms`

### Round 27 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 170.4ms above the peer median (170.4 sigma); peer-excess 157.0ms

**Evidence**

- `[w04 r27] stage_gap: ready -> arrive (critical worker) = 405.7ms`
- `[w04 r27] peer_compare: comm exceeds peer median by (170.4 sigma) = 170.4ms`

### Round 28 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 170.5ms above the peer median (170.5 sigma); peer-excess 169.8ms

**Evidence**

- `[w04 r28] stage_gap: ready -> arrive (critical worker) = 407.1ms`
- `[w04 r28] peer_compare: comm exceeds peer median by (170.5 sigma) = 170.5ms`

### Round 29 — comm (evidence-backed)

_communication: an explicit wait stage dominates_

w04 arrives last; its comm stage is 169.7ms above the peer median (169.7 sigma); peer-excess 181.7ms

**Evidence**

- `[w04 r29] stage_gap: ready -> arrive (critical worker) = 411.0ms`
- `[w04 r29] peer_compare: comm exceeds peer median by (169.7 sigma) = 169.7ms`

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
| 6 | fetch | data_path (weak) | yes |
| 7 | fetch | data_path (evidence-backed) | yes |
| 8 | fetch | data_path (evidence-backed) | yes |
| 9 | fetch | data_path (evidence-backed) | yes |
| 10 | compute | compute (evidence-backed) | yes |
| 11 | compute | compute (evidence-backed) | yes |
| 12 | compute | compute (weak) | yes |
| 13 | compute | compute (evidence-backed) | yes |
| 14 | compute | compute (evidence-backed) | yes |
| 15 | compute | compute (evidence-backed) | yes |
| 16 | compute | compute (evidence-backed) | yes |
| 17 | compute | compute (evidence-backed) | yes |
| 18 | compute | compute (evidence-backed) | yes |
| 19 | compute | compute (evidence-backed) | yes |
| 20 | comm | comm (evidence-backed) | yes |
| 21 | comm | comm (evidence-backed) | yes |
| 22 | comm | comm (evidence-backed) | yes |
| 23 | comm | comm (evidence-backed) | yes |
| 24 | comm | comm (evidence-backed) | yes |
| 25 | comm | comm (evidence-backed) | yes |
| 26 | comm | comm (evidence-backed) | yes |
| 27 | comm | comm (evidence-backed) | yes |
| 28 | comm | comm (evidence-backed) | yes |
| 29 | comm | comm (evidence-backed) | yes |

`no*` means the analyser declined to claim a cause (unknown/weak) where a cause existed; that is a recall miss, not a wrong answer. An evidence-backed `no` would be a false claim — the bench treats those as failures.
