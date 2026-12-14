"""Persistent translation history (JSON on disk)."""
from __future__ import annotations

import json
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class HistoryEntry:
    original: str
    translated: str
    source_language: str = "auto"
    target_language: str = "ar"
    timestamp: float = 0.0

    @property
    def time_label(self) -> str:
        return time.strftime("%Y-%m-%d %H:%M", time.localtime(self.timestamp))


class HistoryStore:
    """Append-only history with a cap; newest first when listed."""

    def __init__(self, path: Path | None = None, limit: int = 500):
        self.path = Path(path) if path else None
        self.limit = max(0, limit)
        self._entries: list[HistoryEntry] = []
        self._lock = threading.Lock()
        if self.path:
            self._load()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        if not isinstance(data, list):
            return
        for item in data:
            if isinstance(item, dict) and item.get("original"):
                self._entries.append(HistoryEntry(
                    original=str(item.get("original", "")),
                    translated=str(item.get("translated", "")),
                    source_language=str(item.get("source_language", "auto")),
                    target_language=str(item.get("target_language", "ar")),
                    timestamp=float(item.get("timestamp", 0) or 0),
                ))
        self._trim()

    def _trim(self):
        if self.limit and len(self._entries) > self.limit:
            self._entries = self._entries[-self.limit:]

    def _save_locked(self):
        if not self.path:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(
                json.dumps([asdict(e) for e in self._entries],
                           ensure_ascii=False, indent=1),
                encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            pass

    def add(self, original: str, translated: str,
            source_language: str = "auto",
            target_language: str = "ar") -> HistoryEntry | None:
        original = (original or "").strip()
        translated = (translated or "").strip()
        if not original or not translated:
            return None
        with self._lock:
            # Skip exact repeat of the most recent entry (auto-mode polls).
            if self._entries and self._entries[-1].original == original:
                return self._entries[-1]
            entry = HistoryEntry(original, translated, source_language,
                                 target_language, time.time())
            self._entries.append(entry)
            self._trim()
            self._save_locked()
            return entry

    def list(self, query: str = "") -> list[HistoryEntry]:
        """Newest first, optionally filtered by a search query."""
        with self._lock:
            entries = list(reversed(self._entries))
        q = (query or "").strip().lower()
        if q:
            entries = [e for e in entries
                       if q in e.original.lower() or q in e.translated.lower()]
        return entries

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()
            self._save_locked()

    def __len__(self) -> int:
        return len(self._entries)
