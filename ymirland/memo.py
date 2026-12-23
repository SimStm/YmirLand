"""Results of slow steps, kept in memory between evaluations: editing a colour does not run the erosion again.

The key is the content of the inputs, so a kept result is always the one a new run would give."""
import hashlib
import threading
from collections import OrderedDict

import numpy as np

LIMIT = 192*1024**2
_kept = OrderedDict()
_lock = threading.Lock()
_busy = {}


def _arrays(value):
    if isinstance(value, np.ndarray):
        return [value]
    if isinstance(value, dict):
        value = value.values()
    return [a for v in value for a in _arrays(v)] if not isinstance(value, (int, float, str)) else []


def clear():
    with _lock:
        _kept.clear()


def remember(name, run, *inputs):
    digest = hashlib.blake2b(name.encode())
    for value in inputs:
        if isinstance(value, np.ndarray):
            digest.update(str((value.shape, value.dtype.str)).encode())
            digest.update(np.ascontiguousarray(value).data)
        else:
            digest.update(repr(value).encode())
    key = digest.digest()
    while True:
        with _lock:
            if key in _kept:
                _kept.move_to_end(key)
                return _kept[key]
            running = _busy.get(key)
            if running is None:
                _busy[key] = threading.Event()
                break
        running.wait()  # another view asked for the same thing a moment ago
    try:
        result = run(*inputs)
        for a in _arrays(result):
            a.setflags(write=False)
        with _lock:
            _kept[key] = result
            while sum(a.nbytes for v in _kept.values() for a in _arrays(v)) > LIMIT and len(_kept) > 1:
                _kept.popitem(last=False)
        return result
    finally:
        with _lock:
            _busy.pop(key).set()
