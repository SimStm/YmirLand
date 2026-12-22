"""Entries of the per-region download cache for data that does not come through ``geography.fetch``.

Byte ranges and query results go into the same folder (``<home>/cache/geography``) as the other downloads, so they
count toward the same size limit, show up in ``geography_cache``, are locked per entry and are written atomically.
"""
import hashlib
import threading
import time

from . import geography


def entry(ctx, key):
    """The cache file of ``key`` (any string that identifies the data)."""
    return ctx.path("cache/geography/" + hashlib.sha256(key.encode()).hexdigest())


def read(ctx, key, ttl):
    """The cached bytes of ``key``, or None when missing or older than ``ttl`` seconds."""
    path = entry(ctx, key)
    try:
        if time.time() - path.stat().st_mtime < ttl:
            return path.read_bytes()
    except OSError:  # not cached, or pruned just now
        pass
    return None


def write(ctx, key, data):
    """Store ``data``. Readers never see half a file."""
    path = entry(ctx, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".{threading.get_ident()}.part")
    temporary.write_bytes(data)
    temporary.replace(path)
    with geography.LOCK:
        geography._written[0] += len(data)
        due = geography._written[0] >= geography.PRUNE_EVERY
        if due:
            geography._written[0] = 0
    if due:
        geography.prune_cache(ctx)
    return path


def lock(ctx, key):
    """One lock per entry, so the same data is never downloaded twice at once."""
    return geography._key_lock(entry(ctx, key).name)


def cached(ctx, key, load, ttl):
    """The bytes of ``key``: from the cache, or ``load()`` stored there. An error in ``load`` stores nothing."""
    with lock(ctx, key):
        data = read(ctx, key, ttl)
        if data is None:
            data = load()
            write(ctx, key, data)
    return data
