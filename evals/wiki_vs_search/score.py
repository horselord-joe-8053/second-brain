"""Compares an answer with the planted facts. The judge never learns who answered."""

from __future__ import annotations

import json
from dataclasses import dataclass

from .ai import Ai, json_from
from .answer import MAX_FINDINGS
from .questions import Fact


@dataclass(frozen=True)
class Judgement:
    """Facts that were found, and the number of findings that contradict the facts."""

    found: set[str]
    contradictions: int


def score(expected: int, judgement: Judgement) -> float:
    """100 x facts found / (facts expected + contradictions)."""
    return 100 * len(judgement.found) / (expected + judgement.contradictions)


def judge_answer(question: str, facts: list[Fact], findings: list[str], ai: Ai) -> Judgement:
    """Ask the judge which facts the findings contain."""
    findings = [f for f in findings if f.strip()][:MAX_FINDINGS]
    if not findings:
        return Judgement(set(), 0)
    data = {
        "facts": {f.key: f.statement for f in facts},
        "findings": {str(i + 1): f for i, f in enumerate(findings)},
    }
    reply = ai.ask(
        "judge",
        "Compare the findings of an answer with the known facts.\n"
        "A fact is found if a finding says the same in any words. Numbers may differ by up to a "
        "quarter. A vague finding that does not name the thing itself does not count.\n"
        "A finding is contradicting only if it cannot be true when the facts are true. "
        "Extra information is not a contradiction.\n"
        'Reply with JSON only: {"facts_found": [fact ids], "contradicting_findings": [numbers]}\n'
        f"Question: {question}\n" + json.dumps(data, ensure_ascii=False),
    )
    out = json_from(reply, dict)
    known = {f.key for f in facts}
    wrong = {str(n) for n in out.get("contradicting_findings", [])} & set(data["findings"])
    return Judgement({str(k) for k in out.get("facts_found", [])} & known, len(wrong))
