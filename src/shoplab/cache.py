"""A disk cache for model calls, so rerunning a notebook is ~free.

LiteLLM looks up every call in ``litellm.cache`` before it reaches a provider, but
ships no backend that keeps answers in a local folder. ``disk_cache`` supplies one:
LiteLLM still decides what counts as the same call (model, messages, tools, ...),
and ``DiskBackend`` only stores and returns the answers.
"""

import json

import diskcache
import litellm
from litellm.caching.base_cache import BaseCache


class DiskBackend(BaseCache):
    """LiteLLM's cache interface over a ``diskcache`` folder; values are kept as JSON."""

    def __init__(self, directory):
        super().__init__()
        self.store = diskcache.Cache(str(directory))

    def set_cache(self, key, value, **kwargs):
        self.store.set(key, json.dumps(value), expire=kwargs.get("ttl"))

    def get_cache(self, key, **kwargs):
        value = self.store.get(key)
        return None if value is None else json.loads(value)

    async def async_set_cache(self, key, value, **kwargs):
        self.set_cache(key, value, **kwargs)

    async def async_get_cache(self, key, **kwargs):
        return self.get_cache(key, **kwargs)

    async def async_set_cache_pipeline(self, cache_list, **kwargs):
        for key, value in cache_list:
            self.set_cache(key, value, **kwargs)

    async def disconnect(self):
        self.store.close()


def disk_cache(directory=".litellm_cache"):
    """A ``litellm.Cache`` that remembers across kernel restarts: assign it to ``litellm.cache``."""
    cache = litellm.Cache(type="local")
    cache.cache = DiskBackend(directory)
    return cache
