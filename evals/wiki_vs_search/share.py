"""Lets the question decide how much space the wiki and the reports found by RAG get."""

from __future__ import annotations

from statistics import median

from .ai import Ai, json_from
from .answer import fill_summaries_first, fill_text
from .search import Hit

TRIES = 3  # an AI may say 1 once and 8 the next time; the middle of three is steadier
MIDDLE = 5.5
LEAST = 0.2  # share that each side always keeps, in case the number is wrong
ONLY_REPORTS, ONLY_WIKI = 3, 8

SCALE = """A company keeps many reports, letters and records. Say how much of them is needed to answer the question below, as a whole number from 1 to 10.
1: one fact from one document is enough.
5: a few documents, or one case seen from several sides.
10: many documents must be brought together, for a total, a comparison, a pattern or an overall judgment.
Judge by what the answer needs, not by how the question sounds: a short question can need everything.
Reply with JSON only: {"score": number}"""


def how_big(question: str, ai: Ai) -> float:
    """From 1, a pure detail, to 10, a pure big-picture question."""
    numbers: list[float] = []
    for _ in range(TRIES):
        try:
            number = float(json_from(ai.ask("split", f"{SCALE}\n\nQuestion: {question}"), dict)["score"])
        except (ValueError, KeyError, TypeError):
            continue
        if 1 <= number <= 10:
            numbers.append(number)
    return median(numbers) if numbers else MIDDLE


def is_detail(score: float) -> bool:
    """A question that one or two documents can answer."""
    return score <= ONLY_REPORTS


def wiki_share(score: float) -> float:
    """Part of the space for the wiki. It slides, so a number that is off by one does little harm."""
    return LEAST + (1 - 2 * LEAST) * (score - 1) / 9


def _both(wiki: list[Hit], reports: list[Hit], limit: int, share: float) -> str:
    """The larger side first. Space that it does not need goes to the other one."""
    sides = [("Wiki pages", share, lambda room: fill_summaries_first(wiki, room)),
             ("Reports", 1 - share, lambda room: fill_text(reports, room))]
    sides.sort(key=lambda side: -side[1])
    (name, part, fill), (other, _, fill_other) = sides
    text = f"{name}:\n\n" + fill(int(limit * part) - 5)
    text = text.rstrip() + f"\n\n{other}:\n\n"
    return text + fill_other(limit - -(-len(text) // 4))


def fill_by_score(wiki: list[Hit], reports: list[Hit], limit: int, score: float) -> str:
    """Share the space by the number of the question."""
    return _both(wiki, reports, limit, wiki_share(score))


def fill_by_range(wiki: list[Hit], reports: list[Hit], limit: int, score: float) -> str:
    """Only the reports for a detail, only the wiki for the big picture, half each between."""
    if is_detail(score):
        return fill_text(reports, limit)
    if score >= ONLY_WIKI:
        return fill_summaries_first(wiki, limit)
    return _both(wiki, reports, limit, 0.5)


def fill_two_tails(wiki: list[Hit], reports: list[Hit], limit: int, score: float) -> str:
    """One side alone at both ends. Between them both sides in full, which is twice the text."""
    if is_detail(score):
        return fill_text(reports, limit)
    if score >= ONLY_WIKI:
        return fill_summaries_first(wiki, limit)
    return f"Wiki pages:\n\n{fill_summaries_first(wiki, limit).rstrip()}\n\nReports:\n\n{fill_text(reports, limit)}"


def fill_dial(wiki: list[Hit], reports: list[Hit], limit: int, score: float) -> str:
    """1 is only reports, 2 leaves about 10% to the wiki, and so on up to 10, only wiki."""
    share = (score - 1) / 9
    if share <= 0:
        return fill_text(reports, limit)
    if share >= 1:
        return fill_summaries_first(wiki, limit)
    return _both(wiki, reports, limit, share)
