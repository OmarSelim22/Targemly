"""Continuous auto-translate watcher.

Watches a fixed dialogue region: captures it on an interval, OCRs it,
and only translates when the text has actually changed AND stayed stable
for the debounce window (so half-typed dialogue lines don't spam the
translator). The decision logic (ChangeDetector) is pure and unit-tested;
the thread loop takes injected capture/OCR/translate callables.
"""
from __future__ import annotations

import hashlib
import re
import threading
import time


def normalise(text: str) -> str:
    cleaned = re.sub(r"[^\w\s]", " ", (text or "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def text_fingerprint(text: str) -> str:
    return hashlib.sha1(normalise(text).encode("utf-8")).hexdigest()


def similarity(a: str, b: str) -> float:
    """Cheap token-overlap similarity in [0, 1] (OCR jitter tolerant)."""
    ta, tb = set(normalise(a).split()), set(normalise(b).split())
    if not ta and not tb:
        return 1.0
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


class ChangeDetector:
    """Decides when a newly OCR'd text deserves a translation.

    Rules:
    - shorter than min_chars -> ignore (OCR noise / empty box)
    - same as last translated (or >=92% similar) -> ignore
    - must be seen unchanged for debounce_ms before firing, so a line
      that is still typing out only translates once it settles.
    """

    def __init__(self, debounce_ms: int = 450, min_chars: int = 3):
        self.debounce_s = max(0, debounce_ms) / 1000.0
        self.min_chars = max(1, min_chars)
        self._pending_text = ""
        self._pending_since: float | None = None
        self._last_translated = ""

    def reset(self):
        self._pending_text = ""
        self._pending_since = None
        self._last_translated = ""

    def feed(self, text: str, now: float | None = None) -> str | None:
        """Return the text to translate now, or None to keep waiting."""
        now = time.monotonic() if now is None else now
        cleaned = (text or "").strip()
        if len(cleaned) < self.min_chars:
            self._pending_text = ""
            self._pending_since = None
            return None
        if cleaned == self._last_translated or \
                similarity(cleaned, self._last_translated) >= 0.92:
            self._pending_text = ""
            self._pending_since = None
            return None
        if normalise(cleaned) != normalise(self._pending_text):
            self._pending_text = cleaned
            self._pending_since = now
            # Zero debounce: fire immediately.
            if self.debounce_s == 0:
                return self._fire(cleaned)
            return None
        # Same pending text again: fire once it has been stable long enough.
        if self._pending_since is not None and \
                now - self._pending_since >= self.debounce_s:
            return self._fire(cleaned)
        return None

    def _fire(self, text: str) -> str:
        self._last_translated = text
        self._pending_text = ""
        self._pending_since = None
        return text


class AutoWatcher:
    """Background thread: capture -> OCR -> detect change -> translate.

    Callbacks:
      capture_fn() -> PIL image
      ocr_fn(image) -> str
      on_translation(original, translated)
      on_error(message)
    """

    def __init__(self, capture_fn, ocr_fn, translate_fn, on_translation,
                 on_error=None, interval_ms: int = 700,
                 debounce_ms: int = 450, min_chars: int = 3):
        self._capture = capture_fn
        self._ocr = ocr_fn
        self._translate = translate_fn
        self._on_translation = on_translation
        self._on_error = on_error or (lambda _msg: None)
        self.interval_s = max(0.1, interval_ms / 1000.0)
        self.detector = ChangeDetector(debounce_ms, min_chars)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self):
        if self.running:
            return
        self._stop.clear()
        self.detector.reset()
        self._thread = threading.Thread(target=self._loop, daemon=True,
                                        name="targemly-watcher")
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None

    def _loop(self):
        consecutive_errors = 0
        while not self._stop.is_set():
            try:
                image = self._capture()
                text = self._ocr(image)
                to_translate = self.detector.feed(text)
                if to_translate:
                    translated = self._translate(to_translate)
                    if translated:
                        self._on_translation(to_translate, translated)
                consecutive_errors = 0
            except Exception as exc:
                consecutive_errors += 1
                # Report the first error, then stay quiet while it persists
                # (e.g. Tesseract missing) instead of spamming the overlay.
                if consecutive_errors == 1:
                    self._on_error(str(exc))
            self._stop.wait(self.interval_s)
