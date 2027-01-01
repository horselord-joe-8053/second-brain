"""Reads only the useful parts of long texts. Works in the same way for original documents and wiki pages."""

from __future__ import annotations

import re

from .search import Embed, Hit

PART = 400  # characters per part, about 100 tokens
LOOK = 3  # texts are considered until they fill this many times the limit


def _label(text: str) -> str:
    """Title or first sentence, so that a part still says what it is about."""
    first = text.strip().split("\n", 1)[0].lstrip("# ").strip()
    return re.split(r"(?<=[.!?])\s", first)[0][:80]


def split_parts(text: str, most: int = PART) -> list[str]:
    """Split at lines and sentences, join small pieces again, and put the label before each part."""
    label = _label(text)
    pieces = [s for line in text.split("\n") if line.strip() for s in re.split(r"(?<=[.!?])\s+", line.strip())]
    parts: list[str] = []
    for piece in pieces:
        if parts and len(parts[-1]) + len(piece) < most:
            parts[-1] += " " + piece
        else:
            parts.append(piece)
    return [p if p.lstrip("# ").startswith(label) else f"{label}: {p}" for p in (q.lstrip("# ") for q in parts)]


def best_parts(hits: list[Hit], question: str, limit: int, embed: Embed) -> str:
    """Fill the limit with the parts closest in meaning to the question, taken from the best texts only."""
    chosen: list[Hit] = []
    for hit in hits:
        if sum(len(h.text) for h in chosen) >= LOOK * limit * 4:
            break
        chosen.append(hit)
    parts = list(dict.fromkeys(p for h in chosen for p in split_parts(h.text)))
    if not parts:
        return ""
    asked, *vectors = embed([question, *parts])
    near = sorted(range(len(parts)), key=lambda i: -sum(a * b for a, b in zip(asked, vectors[i], strict=True)))
    taken, room = [], limit * 4
    for i in near:
        if len(parts[i]) + 2 <= room:
            taken.append(i)
            room -= len(parts[i]) + 2
    return "\n\n".join(parts[i] for i in sorted(taken))
