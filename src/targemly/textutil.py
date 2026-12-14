"""Text cleanup helpers shared by OCR output and translation input."""
from __future__ import annotations

import re

_MULTI_SPACE = re.compile(r"[ \t]+")
_MULTI_NEWLINE = re.compile(r"\n{3,}")
# Characters OCR commonly hallucinates at line edges
_EDGE_JUNK = "|\\/_~^`'\"«»•·"


def clean_ocr_text(text: str) -> str:
    """Normalise raw OCR output into translatable text."""
    if not text:
        return ""
    lines = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = _MULTI_SPACE.sub(" ", raw).strip()
        line = line.strip(_EDGE_JUNK).strip()
        # Drop lines that are pure punctuation/numbers-noise with no letters
        if line and any(ch.isalpha() for ch in line):
            lines.append(line)
    joined = "\n".join(lines)
    return _MULTI_NEWLINE.sub("\n\n", joined).strip()


def join_wrapped_lines(text: str) -> str:
    """Join lines that were wrapped mid-sentence (no ending punctuation)."""
    if not text:
        return ""
    out: list[str] = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if out and out[-1][-1] not in ".!?:;…؟":
            out[-1] = f"{out[-1]} {line}"
        else:
            out.append(line)
    return "\n".join(out)


def prepare_for_translation(text: str) -> str:
    return join_wrapped_lines(clean_ocr_text(text))
