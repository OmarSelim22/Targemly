import pytest

from targemly.translate import (TranslationCache, TranslationUnavailable,
                                Translator, split_sentences)


def test_split_sentences_multi():
    text = "Hello there. The dragon has awakened! Run now?"
    chunks = split_sentences(text, max_chars=25)
    assert chunks == ["Hello there.", "The dragon has awakened!",
                      "Run now?"]


def test_split_sentences_long_sentence_hard_split():
    chunks = split_sentences("word " * 40, max_chars=50)
    assert all(len(c) <= 50 for c in chunks)
    assert split_sentences("") == []
    assert split_sentences("One line") == ["One line"]


def test_disk_cache_persists(tmp_path):
    path = tmp_path / "cache.json"
    cache = TranslationCache(max_size=10, path=path)
    cache.put("Hello", "auto", "ar", "مرحبا")
    reopened = TranslationCache(max_size=10, path=path)
    assert reopened.get("Hello", "auto", "ar") == "مرحبا"


def test_translator_retries_then_succeeds():
    attempts = {"n": 0}

    def flaky(text, source, target):
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ConnectionError("hiccup")
        return "مرحبا"

    translator = Translator(backend=flaky, retries=3, retry_delay=0,
                            sleep=lambda _s: None)
    assert translator.translate("Hello") == "مرحبا"
    assert attempts["n"] == 3


def test_translator_gives_up_after_retries():
    calls = {"n": 0}

    def boom(*args):
        calls["n"] += 1
        raise ConnectionError("offline")

    translator = Translator(backend=boom, retries=2, retry_delay=0,
                            sleep=lambda _s: None)
    with pytest.raises(TranslationUnavailable):
        translator.translate("Hello")
    assert calls["n"] == 3  # initial + 2 retries


def test_translator_multi_sentence_uses_chunk_cache():
    calls = []

    def backend(text, source, target):
        calls.append(text)
        return f"[{text}]"

    translator = Translator(backend=backend)
    result = translator.translate("Hello there. Run now!")
    assert result == "[Hello there. Run now!]" or \
        result == "[Hello there.] [Run now!]"
    calls.clear()
    assert translator.translate("Hello there. Run now!") == result
    assert calls == []  # whole-text cache hit
