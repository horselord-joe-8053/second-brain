"""Fills the text limit and asks for the answer, in the same way for every system."""

from __future__ import annotations

from .ai import Ai, json_from, tokens
from .search import Hit

ANSWER_WORDS = 200
MAX_FINDINGS = 8

__all__ = ["ANSWER_WORDS", "MAX_FINDINGS", "answer", "fill_text", "tokens"]


def fill_text(hits: list[Hit], limit: int) -> str:
    """Join texts in search order until the limit. The last one is cut to fit."""
    parts: list[str] = []
    seen: set[str] = set()
    room = limit * 4  # characters, see ai.tokens
    for hit in hits:
        if hit.text in seen:
            continue
        seen.add(hit.text)
        # File names are left out: they would tell the AI which side it is reading.
        piece = f"[{len(parts) + 1}] {hit.text}\n\n"[:room]
        parts.append(piece)
        room -= len(piece)
        if room <= 0:
            break
    return "".join(parts)


def answer(question: str, text: str, ai: Ai) -> list[str]:
    """Return up to 8 findings with at most 200 words in total."""
    reply = ai.ask(
        "answer",
        "You advise the head of a company. Answer the question from the documents below only.\n"
        f"Give at most {MAX_FINDINGS} separate findings, most important first, together at most "
        f"{ANSWER_WORDS} words. Name causes, places, companies and rough numbers. "
        "Leave out what the documents do not support.\n"
        "Reply with a JSON list of strings only.\n"
        f"Question: {question}\n\nDocuments:\n{text}",
    )
    left, findings = ANSWER_WORDS, []
    for item in json_from(reply, list)[:MAX_FINDINGS]:
        kept = str(item).split()[:left]
        if kept:
            findings.append(" ".join(kept))
            left -= len(kept)
    return findings
