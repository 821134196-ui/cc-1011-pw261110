# Does prefetch fix every slow round?

One scenario, swept over prefetch depth. Ground truth is used *only* to group rounds into fault eras for this comparison; the analyser never sees it.

## Round groups (from the injected scenario)

- **fetch_fault**: rounds 0–9 (10 rounds)
- **compute_fault**: rounds 10–17 (8 rounds)
- **silent**: rounds 18–23 (6 rounds)

## Elapsed time per depth

| prefetch depth | elapsed | vs depth 0 |
|---|---|---|
| 0 | 14037 ms | +0.0% |
| 1 | 11276 ms | -19.7% |
| 2 | 9900 ms | -29.5% |
| 3 | 8794 ms | -37.4% |

## Mean round duration by fault era

| prefetch depth | fetch_fault | compute_fault | silent |
|---|---|---|---|
| 0 | 742.5ms | 348.0ms | 617.5ms |
| 1 | 592.5ms | 261.7ms | 522.3ms |
| 2 | 454.9ms | 261.7ms | 522.3ms |
| 3 | 344.3ms | 261.7ms | 522.3ms |

## What the analyser still says after prefetch

If prefetch fixed every slow round, the attribution mix would move to healthy/unknown. It does not: compute and barrier rounds persist, and the analyser keeps naming them.

| prefetch depth | data_path | compute | comm | barrier | mixed | unknown |
|---|---|---|---|---|---|---|
| 0 | 10 | 8 | 0 | 6 | 0 | 0 |
| 1 | 10 | 8 | 0 | 6 | 0 | 0 |
| 2 | 8 | 8 | 0 | 6 | 0 | 2 |
| 3 | 6 | 8 | 0 | 6 | 0 | 4 |

## The counter-example, stated plainly

- Total time dropped from 14037 ms to 8794 ms as prefetch depth went 0 → 3.
- Data-path rounds: 742.5ms → 344.3ms. Prefetch helps — but the stall that exceeds the look-ahead window still lands, so even a deep prefetch leaves rounds that are *still* data-path-bound.
- Compute-straggler rounds: 348.0ms → 261.7ms. The gap narrows only because the *fetch* part shrank; the compute excess itself is unchanged, and the analyser keeps labelling these rounds `compute`.
- Rounds with an invisible worker: 617.5ms → 522.3ms. These rounds are paced by the coordinator's round timeout, not by data loading; prefetch cannot shorten a wait for a worker whose status never arrives.

**Conclusion:** prefetch shrinks the data-path contribution up to its look-ahead window and then saturates. Rounds paced by compute or by an invisible worker remain slow, and the analyser keeps saying so — with evidence — after the prefetch change. "Add prefetch" is therefore not a fix for every slow round.