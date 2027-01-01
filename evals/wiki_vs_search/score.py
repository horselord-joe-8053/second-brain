"""Compares an answer with the planted facts. The judge never learns who answered."""

from __future__ import annotations

import json
from dataclasses import dataclass

from .ai import Ai, json_from
from .answer import MAX_FINDINGS
from .questions import Fact

ATTEMPTS = 3  # the judge is asked again if its reply has the wrong shape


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
    prompt = (
        "Compare the findings of an answer with the known facts.\n"
        "A fact is found if the findings say the same in any words, also when several findings say it "
        "together. Numbers may differ by up to a "
        "quarter. A vague finding that does not name the thing itself does not count.\n"
        "A finding is contradicting only if it cannot be true when the facts are true. "
        "Extra information is not a contradiction.\n"
        "Reply with JSON only. Give every fact, by its name, a 1 if it is found or a 0 if not: "
        f'{{"facts": {json.dumps({f.key: 0 for f in facts})}, "contradicting_findings": [numbers]}}\n'
        f"Question: {question}\n" + json.dumps(data, ensure_ascii=False)
    )
    for _ in range(ATTEMPTS):
        out = json_from(ai.ask("judge", prompt), dict)
        verdicts = out.get("facts")
        # Every fact needs a verdict. A reply in another shape once counted as "nothing found".
        if isinstance(verdicts, dict) and set(verdicts) == set(data["facts"]) and set(verdicts.values()) <= {0, 1}:
            wrong = {str(n) for n in out.get("contradicting_findings", [])} & set(data["findings"])
            return Judgement({k for k, v in verdicts.items() if v}, len(wrong))
    raise ValueError(f"the judge did not give a verdict for every fact: {out}")
