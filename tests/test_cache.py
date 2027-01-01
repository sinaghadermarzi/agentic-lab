"""The disk cache: a repeated call is answered from disk, even by a fresh process."""

import asyncio

import litellm
import pytest

from shoplab.cache import disk_cache

CALL = {"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": "hi"}]}


@pytest.fixture(autouse=True)
def restore_cache():
    before = litellm.cache
    yield
    litellm.cache = before


def ask(text, **kw):
    """One offline completion: ``mock_response`` is what the provider would say."""
    return litellm.completion(**CALL, mock_response=text, **kw).choices[0].message.content


def test_second_call_is_answered_from_disk(tmp_path):
    litellm.cache = disk_cache(tmp_path)
    assert ask("first") == "first"
    litellm.cache = disk_cache(tmp_path)        # a restarted kernel: same folder, new object
    assert ask("second") == "first"


def test_a_different_question_is_not_a_hit(tmp_path):
    litellm.cache = disk_cache(tmp_path)
    ask("first")
    assert ask("second", temperature=1) == "second"


def test_async_calls_share_the_same_store(tmp_path):
    litellm.cache = disk_cache(tmp_path)
    ask("first")
    hit = asyncio.run(litellm.acompletion(**CALL, mock_response="second"))
    assert hit.choices[0].message.content == "first"
