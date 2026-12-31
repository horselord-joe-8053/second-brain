"""Applies the pass rules, which were fixed in the plan before any result existed."""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass
from statistics import mean

WIDE = 10  # questions whose answer is spread over at least this many documents
NEEDED_GAIN = 10.0  # points; a smaller gain does not matter in practice
RESAMPLES = 10_000
TAIL = 0.0125  # each side of a 97.5% interval; strict, because a second look is allowed


@dataclass(frozen=True)
class Pair:
    """Both scores for one question."""

    company: str
    width: int
    wiki: float
    raw: float


@dataclass(frozen=True)
class Verdict:
    """The answer, and the numbers behind it."""

    answer: str
    mean_gain: float
    low: float
    high: float
    company_gains: dict[str, float]
    questions: int


def decide(pairs: list[Pair], *, seed: int = 1) -> Verdict:
    """Return true, false or too close to call for the wide questions."""
    gains: dict[str, list[float]] = defaultdict(list)
    for p in pairs:
        if p.width >= WIDE:
            gains[p.company].append(p.wiki - p.raw)
    if not gains:
        raise ValueError("no wide questions: a verdict is not possible")
    everything = [g for gs in gains.values() for g in gs]
    rng = random.Random(seed)
    # Resample within each company, so that every company keeps its weight.
    means = sorted(
        mean(x for gs in gains.values() for x in rng.choices(gs, k=len(gs)))
        for _ in range(RESAMPLES)
    )
    low, high = means[int(RESAMPLES * TAIL)], means[int(RESAMPLES * (1 - TAIL)) - 1]
    per_company = {c: mean(gs) for c, gs in gains.items()}
    positive = sum(g > 0 for g in per_company.values())
    needed = 4 if len(per_company) == 5 else len(per_company)
    gain = mean(everything)
    if gain >= NEEDED_GAIN and low > 0 and positive >= needed:
        answer = "true"
    elif high < NEEDED_GAIN:
        answer = "false"
    else:
        answer = "too close to call"
    return Verdict(answer, gain, low, high, per_company, len(everything))
