"""Translation with in-memory LRU + persistent disk cache, retries,
and multi-sentence chunking.

Primary backend: deep-translator's GoogleTranslator (no API key needed).
Failures raise TranslationUnavailable with a message the overlay can show;
the original text is never lost.
"""
from __future__ import annotations

import json
import re
import threading
import time
from collections import OrderedDict
from pathlib import Path


class TranslationUnavailable(RuntimeError):
    pass


class TranslationCache:
    """LRU cache, optionally persisted to a JSON file on disk."""

    def __init__(self, max_size: int = 2000, path: Path | None = None):
        self.max_size = max(0, max_size)
        self.path = Path(path) if path else None
        self._store: OrderedDict[tuple[str, str, str], str] = OrderedDict()
        self._lock = threading.Lock()
        if self.path:
            self._load()

    # -- persistence ------------------------------------------------------
    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        if not isinstance(data, list):
            return
        for item in data:
            try:
                text, source, target, translated = item
            except (TypeError, ValueError):
                continue
            self._store[(str(text), str(source), str(target))] = str(translated)
        self._trim()

    def _save_locked(self):
        if not self.path:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            rows = [[t, s, tg, tr] for (t, s, tg), tr in self._store.items()]
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(rows, ensure_ascii=False),
                           encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            pass  # cache persistence must never break translation

    def _trim(self):
        while len(self._store) > self.max_size:
            self._store.popitem(last=False)

    # -- API ----------------------------------------------------------------
    def get(self, text: str, source: str, target: str) -> str | None:
        key = (text, source, target)
        with self._lock:
            if key not in self._store:
                return None
            self._store.move_to_end(key)
            return self._store[key]

    def put(self, text: str, source: str, target: str, translated: str) -> None:
        if self.max_size == 0:
            return
        key = (text, source, target)
        with self._lock:
            self._store[key] = translated
            self._store.move_to_end(key)
            self._trim()
            self._save_locked()

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
            self._save_locked()

    def __len__(self) -> int:
        return len(self._store)


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?؟…])\s+|\n+")


def split_sentences(text: str, max_chars: int = 450) -> list[str]:
    """Split long/multi-sentence text into backend-sized chunks."""
    text = (text or "").strip()
    if not text:
        return []
    parts = [p.strip() for p in _SENTENCE_SPLIT.split(text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for part in parts:
        # A single very long sentence is hard-split.
        while len(part) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(part[:max_chars])
            part = part[max_chars:].strip()
        if not part:
            continue
        candidate = f"{current} {part}".strip() if current else part
        if len(candidate) <= max_chars:
            current = candidate
        else:
            chunks.append(current)
            current = part
    if current:
        chunks.append(current)
    return chunks


def _google_translate(text: str, source: str, target: str) -> str:
    from deep_translator import GoogleTranslator

    return GoogleTranslator(source=source, target=target).translate(text)


class Translator:
    def __init__(self, source: str = "auto", target: str = "ar",
                 cache_size: int = 2000, backend=None,
                 cache_path: Path | None = None, retries: int = 3,
                 retry_delay: float = 0.6, sleep=time.sleep):
        self.source = source
        self.target = target
        self.cache = TranslationCache(cache_size, path=cache_path)
        self._backend = backend or _google_translate
        self.retries = max(0, retries)
        self.retry_delay = retry_delay
        self._sleep = sleep

    def _translate_chunk(self, chunk: str) -> str:
        cached = self.cache.get(chunk, self.source, self.target)
        if cached is not None:
            return cached
        last_exc: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                result = self._backend(chunk, self.source, self.target)
                result = (result or "").strip()
                if result:
                    self.cache.put(chunk, self.source, self.target, result)
                return result
            except ImportError as exc:
                raise TranslationUnavailable(
                    "مكتبة الترجمة مش متثبتة. شغّل: pip install deep-translator"
                ) from exc
            except Exception as exc:  # network hiccup -> retry with backoff
                last_exc = exc
                if attempt < self.retries:
                    self._sleep(self.retry_delay * (attempt + 1))
        raise TranslationUnavailable(
            "الترجمة فشلت بعد كذا محاولة — اتأكد من النت وحاول تاني.\n"
            f"Translation failed after retries (check your connection): {last_exc}"
        )

    def translate(self, text: str) -> str:
        text = (text or "").strip()
        if not text:
            return ""
        cached = self.cache.get(text, self.source, self.target)
        if cached is not None:
            return cached
        chunks = split_sentences(text)
        translated = " ".join(
            self._translate_chunk(c) for c in chunks).strip()
        if translated:
            self.cache.put(text, self.source, self.target, translated)
        return translated
