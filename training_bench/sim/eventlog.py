"""Event log format shared by simulator and recorder.

One JSON object per line.  Every event has at least:
    seq, round, worker, phase, ts      # ts is worker-local milliseconds
Worker-level samples (round = -1) come from the "probe" stage.  The very last
line is the run footer, from the coordinator.

The format is deliberately flat: it is what a real trainer would write from a
logging callback, and it reads with `json.loads` per line in any downstream
tool.  Absent events are simply absent — consumers must not assume a worker
appeared in a given round.
"""

from __future__ import annotations

import json
from typing import Iterable, Iterator


FOOTER_WORKER = "__run__"


def dump_event(fp, event: dict) -> None:
    fp.write(json.dumps(event, separators=(",", ":"), sort_keys=True))
    fp.write("\n")


def dump_run(fp, event: dict) -> None:
    event = dict(event, worker=FOOTER_WORKER, phase="run")
    dump_event(fp, event)


def read_events(fp) -> Iterator[dict]:
    """Yield every JSON object from a JSONL stream.

    Malformed lines are skipped with a marker event so a truncated log does
    not abort analysis — diagnosing a half-written log is part of the job.
    """
    for lineno, line in enumerate(fp, 1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            yield {"_bad_line": lineno}
            continue
        if not isinstance(obj, dict):
            yield {"_bad_line": lineno}
            continue
        yield obj


def iter_events(events: Iterable[dict]) -> Iterator[dict]:
    for ev in events:
        if "_bad_line" in ev:
            continue
        yield ev
