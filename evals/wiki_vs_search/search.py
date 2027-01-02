"""Simple search over raw documents, and a strong search that works on top of either side."""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from retail_brain.lexical_search.tantivy_index import TantivyLexicalIndex
from retail_brain.rerank import listwise_rerank, parse_ranked_ids_from_llm
from retail_brain.rrf import reciprocal_rank_fusion
from tests.retail_multi_profiles.lib.raw_chunking import chunk_text_windows
from tests.retail_multi_profiles.lib.raw_vector_rank import rank_chunks_vector

from .ai import Ai, json_from

Embed = Callable[[list[str]], list[list[float]]]
FIRST_SEARCHES = 6
MORE_SEARCHES = 3
PER_SEARCH = 30  # hits kept per search; enough to fill the largest text limit
REORDERED = 20
PREVIEW = 300  # characters of each text that the ordering step sees
PASSAGE = 300  # further characters, from the passage that fits the question
COMMON = frozenset(
    "a about all an and any are as at be been by did do does for from had has have how in into is it its many much "
    "not of on or our that the their them there they this to us was we were what when where which who why with".split()
)


@dataclass(frozen=True)
class Hit:
    """One piece of text that a search returned."""

    key: str
    text: str
    documents: int = 1  # how many original documents the text was made from
    whole: bool = False  # the page about everything


class Searcher(Protocol):
    """Either side: raw documents or the wiki."""

    def search(self, query: str) -> list[Hit]:
        """Best hits first."""
        ...


def pretend_embed(texts: list[str]) -> list[list[float]]:
    """Free stand-in for embeddings: counts words in 64 groups."""
    out = []
    for text in texts:
        vec = [0.0] * 64
        for w in re.findall(r"[a-z0-9]{3,}", text.lower()):
            vec[hashlib.md5(w.encode()).digest()[0] % 64] += 1
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        out.append([v / norm for v in vec])
    return out


class RawSearch:
    """Search by meaning and by words over the raw documents, merged."""

    def __init__(self, documents: dict[str, str], embed: Embed, folder: Path, *, named: bool = False) -> None:
        """Split the documents and build both indexes in ``folder``.

        With ``named``, every chunk starts with the name of its document, as is usual for long ones.
        """
        self.embed = embed
        self.rows = [
            {"chunk_id": f"{key}#{i}", "text": f"From: {key.replace('-', ' ')}\n\n{piece}" if named else piece}
            for key, text in documents.items()
            for i, piece in enumerate(chunk_text_windows(text))
        ]
        for row, vec in zip(self.rows, embed([r["text"] for r in self.rows]), strict=True):
            row["vector"] = vec
        self.by_id = {r["chunk_id"]: r["text"] for r in self.rows}
        self.word_index = TantivyLexicalIndex(folder)
        self.word_index.rebuild([(r["chunk_id"], r["text"], None) for r in self.rows])

    def search(self, query: str) -> list[Hit]:
        """Merge both rankings."""
        meaning = rank_chunks_vector(self.embed([query])[0], self.rows, top_n=PER_SEARCH)
        merged = reciprocal_rank_fusion(
            [[r["chunk_id"] for r in meaning], self.word_index.search_ids(query, k=PER_SEARCH)]
        )
        return [Hit(k, self.by_id[k]) for k, _ in merged[:PER_SEARCH]]


def _words(text: str) -> set[str]:
    """Words that say something, without a plural s."""
    return {w.rstrip("s") for w in re.findall(r"[^\W_]{2,}", text.lower()) if w not in COMMON}


def preview(question: str, text: str) -> str:
    """The start of a text, and the passage further down that shares most words with the question.

    The start alone hides a detail deep in a long page, so the page would be passed over.
    """
    start, rest = text[:PREVIEW], text[PREVIEW:]
    wanted = _words(question) - _words(start)
    pieces = [p.strip() for p in re.split(r"(?<=[.!?|])\s+|\n+", rest) if p.strip()]
    windows = [" ".join(pieces[i : i + 2])[:PASSAGE] for i in range(len(pieces))]
    best = max(windows, key=lambda w: len(wanted & _words(w)), default="")
    return f"{start} [...] {best}" if wanted & _words(best) else start


def _queries(ai: Ai, role: str, prompt: str, most: int) -> list[str]:
    """Ask for a JSON list of searches."""
    return [str(q) for q in json_from(ai.ask(role, prompt), list) if str(q).strip()][:most]


COMBINED = (
    "Some texts combine several documents, as noted. For a question about totals, patterns or comparisons they "
    "are usually the best start. For a question about one case, the text about that case is.\n"
)
WHOLE = (
    "One text covers all documents. If the question names nothing in particular, it comes first, because a text "
    "about one thing would pass off a part as the whole.\n"
)


def strong_search(
    side: Searcher,
    question: str,
    ai: Ai,
    *,
    combined: bool = False,
    passages: bool = True,
    whole_texts: bool = False,
    detail: bool = False,
) -> list[Hit]:
    """Split the question, look, search again for what is missing, then reorder.

    With ``combined``, the ordering step also learns how many documents each text was made from.
    With ``passages``, it also sees the passage of each text that fits the question,
    and with ``whole_texts`` all of it, as is usual for the chunks of RAG.
    For a ``detail`` the page about everything is left out: it only takes space there.
    """
    lists = [side.search(question)]
    for q in _queries(
        ai,
        "split",
        f"Split this question into at most {FIRST_SEARCHES} short searches that together find "
        f"everything needed to answer it. Reply with a JSON list of strings only.\n{question}",
        FIRST_SEARCHES,
    ):
        lists.append(side.search(q))
    texts = {h.key: h.text for hits in lists for h in hits}
    seen = "\n".join(f"- {t[:PREVIEW]}" for t in list(texts.values())[:REORDERED])
    for q in _queries(
        ai,
        "more",
        f"Question: {question}\nFound so far:\n{seen}\nWhich searches would find what is still "
        f"missing? Reply with a JSON list of at most {MORE_SEARCHES} strings, or [].",
        MORE_SEARCHES,
    ):
        lists.append(side.search(q))
    if detail:
        lists = [[h for h in hits if not h.whole] for hits in lists]
    found = {h.key: h for hits in lists for h in hits}
    merged = reciprocal_rank_fusion([[h.key for h in hits] for hits in lists])
    rows = [{"id": key, "text": found[key].text} for key, _ in merged]
    many = {k: h.documents for k, h in found.items() if combined and h.documents > 1}
    whole = {k for k in many if found[k].whole}
    rows.sort(key=lambda row: row["id"] not in whole)  # never beyond the texts that are looked at

    def note(key: str) -> str:
        if key not in many:
            return ""
        return f"(covers ALL {many[key]} documents) " if key in whole else f"(combines {many[key]} documents) "

    def shown(query: str, text: str) -> str:
        if whole_texts:
            return text
        return preview(query, text) if passages else text[:PREVIEW]

    def order(query: str, pool: list[dict]) -> str:
        listing = "\n".join(
            f"{i}: " + note(r["id"]) + shown(query, r["text"])
            for i, r in enumerate(pool)
        )
        reply = ai.ask(
            "order",
            "Order these texts by how much they help to answer the question. " + (COMBINED if many else "") + (WHOLE if whole else "") +
            f"Reply with a JSON list of their numbers only.\nQuestion: {query}\n{listing}",
        )
        wanted = {str(i) for i in range(len(pool))}
        # The shared helper reads ids from text, so the order goes back as JSON.
        return json.dumps([pool[int(n)]["id"] for n in parse_ranked_ids_from_llm(reply, valid_ids=wanted)])

    ranked = listwise_rerank(question, rows, rank_fn=order, max_candidates=REORDERED)
    kept = {r["id"] for r in ranked}
    return [found[r["id"]] for r in ranked + [r for r in rows if r["id"] not in kept]]
