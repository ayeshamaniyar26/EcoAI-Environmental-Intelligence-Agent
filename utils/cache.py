"""Bounded, process-local TTL cache. Never persist user searches."""

from copy import deepcopy
from threading import RLock
from time import monotonic

from config.settings import CACHE_TTL_SECONDS

_store = {}
_lock = RLock()


def cache_get(key, ttl=CACHE_TTL_SECONDS):
    with _lock:
        if key in _store:
            then, data = _store[key]
            if monotonic() - then < ttl:
                return deepcopy(data)
            del _store[key]


def cache_set(key, value):
    with _lock:
        if len(_store) >= 256:
            _store.pop(next(iter(_store)))
        _store[key] = (monotonic(), deepcopy(value))


def cache_clear_expired(ttl=CACHE_TTL_SECONDS):
    with _lock:
        expired = [k for k, (t, _) in _store.items() if monotonic() - t >= ttl]
        for k in expired:
            del _store[k]
        return len(expired)
