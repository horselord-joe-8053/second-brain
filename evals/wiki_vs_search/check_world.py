"""Proves that a company is sound: answers follow from the documents, and none gives them away."""

from __future__ import annotations

import random
from collections import Counter

from .phrases import CAUSES
from .questions import CLEARLY, Question, make_questions, solve, width_of
from .world import AGGREGATE, Document, World, keeps_facts, make_world

NUMBER_TOLERANCE = 0.25  # the judge accepts numbers that are up to a quarter off


def leaks(d: Document) -> bool:
    """True if one document already sums things up."""
    return bool(AGGREGATE.search(d.text))


def facts_change(w: World, q: Question, documents: set[str]) -> bool:
    """True if these documents alone do not give the full answer."""
    got = {f.key: f.value for f in solve(w, q.kind, documents)}
    for f in q.facts:
        value = got.get(f.key)
        if value is None:
            return True
        if isinstance(f.value, str):
            if value != f.value:
                return True
        elif abs(value - f.value) > NUMBER_TOLERANCE * abs(f.value):
            return True
    return False


def check(w: World, questions: list[Question]) -> list[str]:
    """Return every problem found; an empty list means sound."""
    problems = []
    texts = {d.key: d for d in w.documents}
    for d in w.documents:
        if not keeps_facts(d, d.text):
            problems.append(f"{d.key}: a fact is missing from the text, or it sums things up")
        if d.noise and any(x in d.text for c in CAUSES for x in c.wordings):
            problems.append(f"{d.key}: an unrelated document mentions a defect")
    if len(texts) != len(w.documents):
        problems.append("two documents share a key")
    if len({r.job for r in w.reports}) != len(w.reports):
        problems.append("two reports share a job number")
    counts = Counter(r.cause.name for r in w.reports).most_common(2)
    if counts[0][0] != w.main_cause.name or (len(counts) > 1 and counts[0][1] < CLEARLY * counts[1][1]):
        problems.append("the main defect is not clearly the most frequent")
    rng = random.Random(7)
    for q in questions:
        if set(q.documents) - set(texts):
            problems.append(f"{q.key}: points to a missing document")
        if width_of(len(q.documents)) != q.width:
            problems.append(f"{q.key}: wrong width")
        if list(q.facts) != solve(w, q.kind, set(q.documents)):
            problems.append(f"{q.key}: expected facts do not follow from the fact table")
        if len(q.documents) > 1:
            half = set(rng.sample(q.documents, len(q.documents) // 2))
            if not facts_change(w, q, half):
                problems.append(f"{q.key} ({q.kind}): half of the documents already give the full answer")
        if q.width >= 10 and any(not facts_change(w, q, {k}) for k in q.documents):
            problems.append(f"{q.key} ({q.kind}): one document gives the full answer")
    return problems


def sound_company(seed: int, *, final: bool = False, size: str = "full", tries: int = 100) -> tuple[World, list[Question]]:
    """The first sound company for a seed. This happens before any system runs, so it favors none."""
    for n in range(tries):
        w = make_world(seed * 1000 + n, final=final, size=size)
        questions = make_questions(w)
        if not check(w, questions):
            return w, questions
    raise ValueError(f"no sound company in {tries} tries for seed {seed}")
