"""Translation to Arabic with an LRU cache and graceful fallback.

Primary backend: deep-translator's GoogleTranslator (no API key needed).
If it is missing or the network fails, TranslationUnavailable is raised
with a message the overlay can display; the original text is never lost.
"""
from __future__ import annotations

from collections import OrderedDict


class TranslationUnavailable(RuntimeError):
    pass


class TranslationCache:
    """Small LRU cache so repeated dialogue lines translate instantly."""

    def __init__(self, max_size: int = 500):
        self.max_size = max(0, max_size)
        self._store: OrderedDict[tuple[str, str, str], str] = OrderedDict()

    def get(self, text: str, source: str, target: str) -> str | None:
        key = (text, source, target)
        if key not in self._store:
            return None
        self._store.move_to_end(key)
        return self._store[key]

    def put(self, text: str, source: str, target: str, translated: str) -> None:
        if self.max_size == 0:
            return
        key = (text, source, target)
        self._store[key] = translated
        self._store.move_to_end(key)
        while len(self._store) > self.max_size:
            self._store.popitem(last=False)

    def __len__(self) -> int:
        return len(self._store)


def _google_translate(text: str, source: str, target: str) -> str:
    from deep_translator import GoogleTranslator

    return GoogleTranslator(source=source, target=target).translate(text)


class Translator:
    def __init__(self, source: str = "auto", target: str = "ar",
                 cache_size: int = 500, backend=None):
        self.source = source
        self.target = target
        self.cache = TranslationCache(cache_size)
        self._backend = backend or _google_translate

    def translate(self, text: str) -> str:
        text = (text or "").strip()
        if not text:
            return ""
        cached = self.cache.get(text, self.source, self.target)
        if cached is not None:
            return cached
        try:
            result = self._backend(text, self.source, self.target)
        except ImportError as exc:
            raise TranslationUnavailable(
                "مكتبة الترجمة مش متثبتة. شغّل: pip install deep-translator"
            ) from exc
        except Exception as exc:
            raise TranslationUnavailable(
                "الترجمة فشلت — اتأكد من النت وحاول تاني.\n"
                f"Translation failed (check your connection): {exc}"
            ) from exc
        result = (result or "").strip()
        self.cache.put(text, self.source, self.target, result)
        return result
