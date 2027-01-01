"""Fills the text limit and asks for the answer, in the same way for every system."""

from __future__ import annotations

from .ai import Ai, json_from, tokens
from .search import Hit

ANSWER_WORDS = 200
MAX_FINDINGS = 8
SUMMARIES = 5  # pages whose summary is read before any details
HYBRID_SUMMARIES = 3  # summaries from the wiki in front of the originals

__all__ = ["ANSWER_WORDS", "MAX_FINDINGS", "answer", "fill_hybrid", "fill_summaries_first", "fill_text", "tokens"]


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


def fill_summaries_first(hits: list[Hit], limit: int, pages: int = SUMMARIES) -> str:
    """Like ``fill_text``, but pages that combine documents first show only their summary.

    Such a page starts with a title and one paragraph that sums it up. Details of the same pages
    follow if there is room. This way a comparison can use several pages instead of one.
    """
    first: list[Hit] = []
    rest: list[Hit] = []
    for place, hit in enumerate(hits):
        blocks = hit.text.split("\n\n")
        if place < pages and hit.documents > 1 and len(blocks) > 2:
            first.append(Hit(hit.key, "\n\n".join(blocks[:2])))
            rest.append(Hit(hit.key, f"{blocks[0]}, details\n\n" + "\n\n".join(blocks[2:])))
        else:
            (first if place < pages else rest).append(hit)
    return fill_text(first + rest, limit)


def fill_hybrid(wiki: list[Hit], originals: list[Hit], limit: int) -> str:
    """Summaries of wiki pages that combine documents, then the original documents.

    Each side does what the other cannot: the wiki brings documents together, the originals keep
    every detail. A wiki page about one document only repeats the original, so it is left out.
    """
    combined = [h for h in wiki[:SUMMARIES] if h.documents > 1][:HYBRID_SUMMARIES]
    summaries = fill_text([Hit(h.key, "\n\n".join(h.text.split("\n\n")[:2])) for h in combined], limit // 2)
    top = f"Summaries of several documents:\n\n{summaries}Original documents:\n\n"
    return top + fill_text(originals, limit - len(top) // 4)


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
