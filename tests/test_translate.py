import pytest

from targemly.translate import TranslationCache, TranslationUnavailable, Translator


def test_cache_lru_eviction():
    cache = TranslationCache(max_size=2)
    cache.put("a", "auto", "ar", "أ")
    cache.put("b", "auto", "ar", "ب")
    assert cache.get("a", "auto", "ar") == "أ"  # a becomes most-recent
    cache.put("c", "auto", "ar", "ج")
    assert cache.get("b", "auto", "ar") is None  # b evicted
    assert len(cache) == 2


def test_translator_uses_cache():
    calls = []

    def fake_backend(text, source, target):
        calls.append(text)
        return "مرحبا"

    translator = Translator(backend=fake_backend)
    assert translator.translate("Hello") == "مرحبا"
    assert translator.translate("Hello") == "مرحبا"
    assert calls == ["Hello"]  # second call served from cache


def test_translator_empty_text():
    assert Translator(backend=lambda *a: "x").translate("  ") == ""


def test_translator_failure_is_friendly():
    def boom(*args):
        raise ConnectionError("offline")

    with pytest.raises(TranslationUnavailable):
        Translator(backend=boom).translate("Hello")
