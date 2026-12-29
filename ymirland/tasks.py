"""Progress and cancellation of a long feature. Contract: ``knowledge/product/server.md``.

A long feature says where it is through ``ctx.task``: ``step("imagery", 12)``, then ``tick()`` per finished unit, and
``check()`` or ``wait()`` where it can stop. Nobody has to be listening. The CLI and MCP tell the
stages as they go with ``follow()``. The page names its task in the ``X-Task`` header of ``/api/call`` and follows it by that name.

``plan()`` names every stage before the work starts, so ``snapshot()["checklist"]`` can show them all: what waits, what
runs, what is done, skipped or failed, each with its count, its seconds and its error."""
from __future__ import annotations

import contextlib
import threading
import time


class Cancelled(Exception):
    """The caller gave up. Not a FeatureError: no fallback may swallow it as one more failed source."""


class Task:
    def __init__(self):
        self._lock = threading.Lock()
        self._cancel = threading.Event()
        self.ended = threading.Event()  # finished or cancelled: whoever waits for the result can move on
        self.started = time.monotonic()
        self.stage, self.done, self.total, self.stages = "", 0, 0, ()
        self._records: dict[str, dict] = {}  # stage: state, done, total, begun, seconds, error

    def plan(self, *stages: str) -> None:
        with self._lock:
            self.stages = stages
            self._records = {s: self._records.get(s) or self._record() for s in stages}

    @staticmethod
    def _record(state: str = "waiting") -> dict:
        return {"state": state, "done": 0, "total": 0, "begun": 0.0, "seconds": 0.0, "error": ""}

    def _close(self, state: str = "done", error: str = "") -> None:
        """End the running stage, if it is still running. The lock is held."""
        record = self._records.get(self.stage)
        if record and record["state"] == "running":
            record.update(state=state, seconds=time.monotonic()-record["begun"], error=error,
                          done=record["total"] if state == "done" else record["done"])

    def step(self, stage: str, total: int = 0, done: int = 0) -> None:
        """Start ``stage``, or give the running one its count. ``done``: units an earlier run already finished."""
        self.check()
        with self._lock:
            if stage != self.stage:
                self._close()
            self.stage, self.done, self.total = stage, done, total
            record = self._records.setdefault(stage, self._record())
            if record["state"] != "running":
                record.update(state="running", begun=time.monotonic(), error="")
            record.update(done=done, total=total)

    def skip(self, stage: str) -> None:
        """A planned stage this run does not need."""
        with self._lock:
            self._records.setdefault(stage, self._record())["state"] = "skipped"

    def fail(self, error: str) -> None:
        """The running stage did not do all it should, and the work goes on without the rest."""
        with self._lock:
            self._close("failed", error[:300])

    def end(self) -> None:
        with self._lock:
            self._close()

    def tick(self) -> None:
        with self._lock:
            self.done = min(self.done + 1, self.total) if self.total else 0
            if self.stage in self._records:
                self._records[self.stage]["done"] = self.done

    def cancel(self) -> None:
        self._cancel.set()
        self.ended.set()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    def check(self) -> None:
        if self.cancelled:
            raise Cancelled("cancelled")

    def wait(self, seconds: float) -> None:
        """A sleep that a cancel cuts short."""
        self._cancel.wait(seconds)
        self.check()

    def snapshot(self) -> dict:
        with self._lock:
            now = time.monotonic()
            checklist = [{"stage": name, "state": r["state"], "done": r["done"], "total": r["total"], "error": r["error"],
                          "seconds": round(now-r["begun"] if r["state"] == "running" else r["seconds"], 1)}
                         for name, r in self._records.items()]
            return {"checklist": checklist, "stage": self.stage, "stages": list(self.stages), "done": self.done, "total": self.total,
                    "seconds": round(time.monotonic() - self.started, 1), "cancelled": self.cancelled}


@contextlib.contextmanager
def follow(task: Task, tell, every: float = 5.0, look: float = .25):
    """While the block runs, ``tell(line, units, total)`` the stages of ``task``: at once when a stage changes state, and
    every ``every`` seconds while it counts. ``units`` never goes back, and ``total`` is the units of every stage known so
    far. A task without stages says nothing."""
    over, told, last = threading.Event(), {}, [0.0, 0]

    def round_() -> None:
        checklist = task.snapshot()["checklist"]
        units = sum(r["done"] for r in checklist)
        now = time.monotonic()
        for r in checklist:
            key = (r["state"], r["done"], r["total"], r["error"])
            before = told.get(r["stage"], ("waiting", 0, 0, ""))
            if key == before or r["state"] == before[0] and now - last[0] < every:
                continue
            told[r["stage"]] = key
            last[:] = now, max(last[1], units)
            count = f" {r['done']} of {r['total']}" if r["total"] else ""
            tell(f"{r['stage']}: {r['state']}{count}, {r['seconds']} s" + (f" ({r['error']})" if r["error"] else ""),
                 last[1], sum(x["total"] for x in checklist))

    def loop() -> None:
        while not over.wait(look):
            round_()

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    try:
        yield task
    finally:
        over.set()
        thread.join()
        task.end()
        round_()
