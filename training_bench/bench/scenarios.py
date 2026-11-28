"""Named scenarios for the bench.

Each scenario is a reproducible story, not a random pile.  The report and the
tests run the same names, so "we proved X" refers to a concrete configuration.
"""

from __future__ import annotations

from ..sim.scenario import Scenario, SlowProfile


def three_kinds(**kw) -> Scenario:
    """One straggler of each kind, each active only in its own round band.

    Bands do not overlap, so every slow round has a single known cause and a
    per-kind claim can be checked without a confounding second defect.
    """
    defaults = dict(
        workers=6,
        rounds=30,
        seed=11,
        base_fetch_ms=90.0,
        base_compute_ms=150.0,
        slow=[
            SlowProfile(worker="w01", kind="fetch", magnitude_ms=90,
                        rounds=list(range(0, 10))),
            SlowProfile(worker="w02", kind="compute", magnitude_ms=130,
                        rounds=list(range(10, 20))),
            SlowProfile(worker="w04", kind="comm", magnitude_ms=170,
                        rounds=list(range(20, 30))),
        ],
    )
    defaults.update(kw)
    return Scenario(**defaults)


def with_silence(**kw) -> Scenario:
    """A job where one worker stops reporting status partway through.

    w03 is silent for rounds 8..15 (no events at all); w05 goes probe-only
    (its status endpoint keeps answering, its trainer does not report stages)
    for rounds 20..27.  Both are real processes that still hit the barrier.
    """
    defaults = dict(
        workers=6,
        rounds=30,
        seed=21,
        slow=[
            # Strong enough to be detectable outside the silent window, so the
            # report shows compute attribution *and* barrier attribution in
            # the same run -- the contrast is the point.
            SlowProfile(worker="w01", kind="compute", magnitude_ms=120),
        ],
        silent={"w03": (8, 15)},
        probe_only={"w05": (20, 27)},
    )
    defaults.update(kw)
    return Scenario(**defaults)


def clock_stress(**kw) -> Scenario:
    """Wide clock offsets and fewer probes, to make alignment error visible."""
    defaults = dict(
        workers=5,
        rounds=16,
        seed=31,
        clock_spread_ms=1500,
        jitter_sigma_ms=1.5,
        slow=[
            SlowProfile(worker="w03", kind="fetch", magnitude_ms=120),
        ],
    )
    defaults.update(kw)
    return Scenario(**defaults)


def prefetch_reality(**kw) -> Scenario:
    """The scenario the prefetch experiment uses.

    Three independent faults, laid end to end so a depth sweep can show what
    read-ahead can and cannot do:

      rounds 0..9   -- data-path stalls that *grow*: 100, 190, ... 910ms.  The
                       first few fit inside a look-ahead window; the
                       later ones do not, and raising the depth only moves the
                       threshold: prefetch has a window, not a cure.
      rounds 10..17 -- a compute straggler (110ms).  Prefetch can move data,
                       not math.
      rounds 18..23 -- w04 goes silent.  Every round runs to the coordinator's
                       round timeout waiting for a worker the log cannot see.
                       Prefetch does not change that wait.
    """
    defaults = dict(
        workers=6,
        rounds=24,
        seed=41,
        slow=[
            SlowProfile(worker="w01", kind="fetch", magnitude_ms=100,
                        rounds=list(range(0, 10)), jitter_ms=6.0,
                        schedule={r: 1.0 + 0.9 * r for r in range(10)}),
            SlowProfile(worker="w02", kind="compute", magnitude_ms=110,
                        rounds=list(range(10, 18)), jitter_ms=6.0),
        ],
        silent={"w04": (18, 23)},
    )
    defaults.update(kw)
    return Scenario(**defaults)


def healthy(**kw) -> Scenario:
    """No injected faults.  Used to measure the false-positive rate.

    A correct analyser should produce *zero* evidence-backed attributions on
    this run: every variation is the simulator's own baseline noise.
    """
    defaults = dict(workers=6, rounds=30, seed=51)
    defaults.update(kw)
    return Scenario(**defaults)


SCENARIOS = {
    "healthy": healthy,
    "three_kinds": three_kinds,
    "silence": with_silence,
    "clock_stress": clock_stress,
    "prefetch_reality": prefetch_reality,
}
