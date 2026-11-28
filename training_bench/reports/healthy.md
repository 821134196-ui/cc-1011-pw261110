# Bench run — healthy

## Scenario

- workers: 6, rounds: 30, seed: 51
- prefetch_depth: 0
- injected clock spread: ±400 ms; probe jitter σ = 0.4 ms

## Clock alignment

Cross-worker comparisons are only valid after removing per-worker offsets, which are estimated from probe samples. The residual column bounds how finely two arrivals can be ranked.

| worker | offset | residual (±) | probes | usable |
|---|---|---|---|---|
| w00 | +144.0 ms | ±0.38 ms | 30 | yes |
| w01 | -286.9 ms | ±0.48 ms | 30 | yes |
| w02 | -8.0 ms | ±0.60 ms | 30 | yes |
| w03 | -363.1 ms | ±0.47 ms | 30 | yes |
| w04 | +126.1 ms | ±0.68 ms | 30 | yes |
| w05 | -395.9 ms | ±0.66 ms | 30 | yes |

> The injected offsets are hidden from the analyser; only probe samples are used.

## Rounds

| round | duration | verdict | confidence | critical worker | peer excess |
|---|---|---|---|---|---|
| 0 | 268.0ms | unknown | none | w00 | 20.1ms |
| 1 | 246.9ms | unknown | none | w03 | 10.4ms |
| 2 | 254.4ms | unknown | none | w01 | 12.9ms |
| 3 | 261.1ms | unknown | none | w00 | 27.3ms |
| 4 | 252.9ms | unknown | none | w02 | 16.0ms |
| 5 | 247.4ms | unknown | none | w04 | 7.3ms |
| 6 | 264.0ms | unknown | none | w02 | 32.1ms |
| 7 | 263.1ms | unknown | none | w05 | 23.8ms |
| 8 | 253.0ms | unknown | none | w05 | 14.0ms |
| 9 | 270.7ms | unknown | none | w02 | 38.8ms |
| 10 | 255.6ms | unknown | none | w01 | 6.9ms |
| 11 | 258.1ms | unknown | none | w05 | 19.8ms |
| 12 | 252.2ms | unknown | none | w04 | 9.8ms |
| 13 | 271.7ms | unknown | none | w02 | 23.4ms |
| 14 | 259.5ms | unknown | none | w05 | 27.8ms |
| 15 | 257.4ms | unknown | none | w03 | 21.6ms |
| 16 | 253.2ms | unknown | none | w03 | 23.5ms |
| 17 | 239.1ms | unknown | none | w01 | 11.8ms |
| 18 | 257.9ms | unknown | none | w02 | 22.6ms |
| 19 | 256.2ms | unknown | none | w01 | 15.6ms |
| 20 | 255.6ms | unknown | none | w04 | 17.9ms |
| 21 | 256.7ms | unknown | none | w00 | 21.1ms |
| 22 | 261.9ms | unknown | none | w03 | 14.4ms |
| 23 | 263.8ms | unknown | none | w05 | 29.1ms |
| 24 | 282.4ms | unknown | none | w03 | 39.3ms |
| 25 | 249.8ms | unknown | none | w00 | 16.8ms |
| 26 | 249.9ms | unknown | none | w00 | 19.6ms |
| 27 | 254.4ms | unknown | none | w05 | 14.9ms |
| 28 | 254.2ms | unknown | none | w00 | 10.5ms |
| 29 | 254.2ms | unknown | none | w00 | 12.2ms |

Verdicts: {'unknown': 30}

Confidence: {'none': 30}

## What the log supports, and what it does not

The sections below quote the evidence each evidence-backed verdict rests on. Rounds whose verdict is `unknown` are kept explicitly: a silent node or a barrier tie is a fact about the *observation*, not about the training job.

### Round 0 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r0] stage_gap: ready -> arrive (critical worker) = 267.7ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 1 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w03 r1] stage_gap: ready -> arrive (critical worker) = 246.2ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 2 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w01 r2] stage_gap: ready -> arrive (critical worker) = 253.8ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 3 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r3] stage_gap: ready -> arrive (critical worker) = 262.0ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 4 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w02 r4] stage_gap: ready -> arrive (critical worker) = 252.3ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 5 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w04 r5] stage_gap: ready -> arrive (critical worker) = 245.8ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 6 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w02 r6] stage_gap: ready -> arrive (critical worker) = 264.0ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 7 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w05 r7] stage_gap: ready -> arrive (critical worker) = 263.6ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 8 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w05 r8] stage_gap: ready -> arrive (critical worker) = 254.9ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 9 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w02 r9] stage_gap: ready -> arrive (critical worker) = 270.5ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 10 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w01 r10] stage_gap: ready -> arrive (critical worker) = 255.3ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 11 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w05 r11] stage_gap: ready -> arrive (critical worker) = 257.3ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 12 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w04 r12] stage_gap: ready -> arrive (critical worker) = 251.6ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 13 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w02 r13] stage_gap: ready -> arrive (critical worker) = 272.5ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 14 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w05 r14] stage_gap: ready -> arrive (critical worker) = 258.7ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 15 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w03 r15] stage_gap: ready -> arrive (critical worker) = 256.5ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 16 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w03 r16] stage_gap: ready -> arrive (critical worker) = 252.0ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 17 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w01 r17] stage_gap: ready -> arrive (critical worker) = 239.6ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 18 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w02 r18] stage_gap: ready -> arrive (critical worker) = 258.9ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 19 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w01 r19] stage_gap: ready -> arrive (critical worker) = 256.4ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 20 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w04 r20] stage_gap: ready -> arrive (critical worker) = 255.7ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 21 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r21] stage_gap: ready -> arrive (critical worker) = 255.7ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 22 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w03 r22] stage_gap: ready -> arrive (critical worker) = 261.5ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 23 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w05 r23] stage_gap: ready -> arrive (critical worker) = 264.3ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 24 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w03 r24] stage_gap: ready -> arrive (critical worker) = 283.5ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 25 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r25] stage_gap: ready -> arrive (critical worker) = 250.2ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 26 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r26] stage_gap: ready -> arrive (critical worker) = 250.7ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 27 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w05 r27] stage_gap: ready -> arrive (critical worker) = 254.8ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 28 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r28] stage_gap: ready -> arrive (critical worker) = 255.1ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

### Round 29 — unknown (none)

_unknown: the log does not support a single cause_

the last arrival is later than peers but no stage clears significance

**Evidence**

- `[w00 r29] stage_gap: ready -> arrive (critical worker) = 255.5ms`

**Not decided by this log**

- excess is real but unattributed; possible causes include scheduling, contention, or several small effects

## Oracle cross-check (ground truth, for auditing the analyser)

This table compares the analyser's evidence-backed verdicts with the simulator's injected facts. It is a test of the analyser, not an input to it.

| round | injected cause | analyser | match |
|---|---|---|---|
| 0 | healthy | unknown (none) | yes |
| 1 | healthy | unknown (none) | yes |
| 2 | healthy | unknown (none) | yes |
| 3 | healthy | unknown (none) | yes |
| 4 | healthy | unknown (none) | yes |
| 5 | healthy | unknown (none) | yes |
| 6 | healthy | unknown (none) | yes |
| 7 | healthy | unknown (none) | yes |
| 8 | healthy | unknown (none) | yes |
| 9 | healthy | unknown (none) | yes |
| 10 | healthy | unknown (none) | yes |
| 11 | healthy | unknown (none) | yes |
| 12 | healthy | unknown (none) | yes |
| 13 | healthy | unknown (none) | yes |
| 14 | healthy | unknown (none) | yes |
| 15 | healthy | unknown (none) | yes |
| 16 | healthy | unknown (none) | yes |
| 17 | healthy | unknown (none) | yes |
| 18 | healthy | unknown (none) | yes |
| 19 | healthy | unknown (none) | yes |
| 20 | healthy | unknown (none) | yes |
| 21 | healthy | unknown (none) | yes |
| 22 | healthy | unknown (none) | yes |
| 23 | healthy | unknown (none) | yes |
| 24 | healthy | unknown (none) | yes |
| 25 | healthy | unknown (none) | yes |
| 26 | healthy | unknown (none) | yes |
| 27 | healthy | unknown (none) | yes |
| 28 | healthy | unknown (none) | yes |
| 29 | healthy | unknown (none) | yes |

`no*` means the analyser declined to claim a cause (unknown/weak) where a cause existed; that is a recall miss, not a wrong answer. An evidence-backed `no` would be a false claim — the bench treats those as failures.
