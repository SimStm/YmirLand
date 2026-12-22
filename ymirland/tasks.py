"""Progress and cancellation of a long feature. Contract: ``knowledge/product/server.md``.

A long feature says where it is through ``ctx.task``: ``step("imagery", 12)``, then ``tick()`` per finished unit, and
``check()`` or ``wait()`` where it can stop. Nobody has to be listening: the CLI and MCP run with a task that is never
asked. The page names its task in the ``X-Task`` header of ``/api/call`` and follows it by that name."""
from __future__ import annotations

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

    def plan(self, *stages: str) -> None:
        with self._lock:
            self.stages = stages

    def step(self, stage: str, total: int = 0) -> None:
        self.check()
        with self._lock:
            self.stage, self.done, self.total = stage, 0, total

    def tick(self) -> None:
        with self._lock:
            self.done = min(self.done + 1, self.total) if self.total else 0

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
            return {"stage": self.stage, "stages": list(self.stages), "done": self.done, "total": self.total,
                    "seconds": round(time.monotonic() - self.started, 1), "cancelled": self.cancelled}
