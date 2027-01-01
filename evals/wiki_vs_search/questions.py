"""Questions, and the facts a complete answer must contain, computed from the fact table."""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from statistics import mean

from .phrases import MONTHS, Cause
from .world import Email, Report, World


@dataclass(frozen=True)
class Fact:
    """One statement that a complete answer contains. ``value`` is its core, for checks."""

    key: str
    statement: str
    value: str | float = ""


@dataclass(frozen=True)
class Question:
    """A question whose answer follows from the fact table."""

    key: str
    kind: str
    width: int  # number of documents the answer is spread over: 1, 3, 10 or 30
    text: str
    facts: tuple[Fact, ...]
    documents: tuple[str, ...]  # the documents that hold the answer


Rows = list[Report]
Mails = list[Email]
Solve = Callable[[World, Rows, Mails], list[Fact]]


def _top(values: list) -> tuple:
    """The most frequent value and its count; ties go to the first in the alphabet."""
    if not values:
        return "nothing", 0
    return sorted(Counter(values).items(), key=lambda kv: (-kv[1], str(kv[0])))[0]


def _describe(cause: Cause) -> str:
    """A cause with the words the reports use for it."""
    return f"{cause.name} (in the reports for example: {'; '.join(cause.wordings)})"


def _by_name(rows: Rows) -> dict[str, Cause]:
    return {r.cause.name: r.cause for r in rows}


def _cause_facts(rows: Rows, key: str, text: str) -> list[Fact]:
    """Name the most frequent cause among ``rows`` and how often it occurs."""
    name, n = _top([r.cause.name for r in rows])
    if not n:
        return []
    return [
        Fact(key, text.format(_describe(_by_name(rows)[name])), name),
        Fact(f"{key}_count", f"About {n} of the {len(rows)} repairs in question have this cause.", n),
    ]


def repeat_cause(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """Why customers call again."""
    back = [r for r in rows if r.returned]
    facts = _cause_facts(back, "cause", "The main reason for repeat calls is one and the same defect: {}.")
    supplier, _ = _top([r.supplier for r in back])
    return facts + [Fact("maker", f"The parts that fail this way come from {supplier}.", supplier)]


def many_faces(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """One defect behind different complaints."""
    name, n = _top([r.cause.name for r in rows])
    seen = sorted({r.symptom for r in rows if r.cause.name == name})
    return _cause_facts(rows, "cause", "Very different complaints share one main cause: {}.") + [
        Fact("faces", f"It shows itself in different ways, for example (two are enough): {'; '.join(seen)}.", len(seen))
    ]


def growth(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The defect that grows."""
    name, n = _top([r.cause.name for r in rows])
    hit = Counter(r.month for r in rows if r.cause.name == name)
    if not n:
        return []
    early, late = sum(hit[m] for m in (0, 1, 2)), sum(hit[m] for m in (3, 4, 5))
    return [
        Fact("cause", f"The problem that is growing is this one: {_describe(_by_name(rows)[name])}.", name),
        Fact("early", f"It was rare at first: about {early} cases from January to March.", early),
        Fact("late", f"It became frequent: about {late} cases from April to June.", late),
    ]


def wrong_belief(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """What stores blame, and what it really is."""
    belief, n = _top([r.belief for r in rows if r.belief])
    return [
        Fact("belief", f"Stores blame {belief}, and technicians ruled that out.", belief),
        Fact("belief_count", f"Stores did so in about {n} of the {len(rows)} repairs.", n),
        *_cause_facts(rows, "cause", "The most frequent real cause is: {}."),
    ]


def weak_repair(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The repair that does not last."""
    quick = [r for r in rows if r.quick]
    if not quick:
        return []
    fix, n = _top([r.fix for r in quick])
    back = sum(r.returned for r in quick)
    return [
        Fact("fix", f"The repair that does not last is the quick one, where the technician {fix}.", fix),
        Fact("back", f"About {back} of {n} customers called again after it, within 2 to 4 weeks.", back),
        Fact("better", f"The repair that lasts is the one where the technician {quick[0].cause.real_fix}.", quick[0].cause.real_fix),
    ]


def broken_rule(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """A rule on paper and not in practice."""
    n = sum(r.broke_rule for r in rows)
    return [
        Fact("rule", f"The rule that is not followed: {w.rule[0]}.", w.rule[0]),
        Fact("breach", f"What happens instead: {w.rule[1]}.", w.rule[1]),
        Fact("breach_count", f"This was so in about {n} of the {len(rows)} repairs.", n),
    ]


def late_supplier(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The supplier that keeps us waiting."""
    waits: dict[str, list[int]] = {}
    for r in rows:
        waits.setdefault(r.supplier, []).append(r.wait)
    for m in mails:
        waits.setdefault(m.supplier, []).append(m.weeks)
    if not waits:
        return []
    worst = max(sorted(waits), key=lambda s: mean(waits[s]))
    return [
        Fact("supplier", f"{worst} keeps us waiting far longer than the other suppliers.", worst),
        Fact("weeks", f"With {worst} it takes about {mean(waits[worst]):.0f} weeks; with the others 1 to 2.", mean(waits[worst])),
        Fact("cases", f"That happened about {len(waits[worst])} times.", len(waits[worst])),
    ]


def has_usual_reason(mails: Mails) -> bool:
    """True if every supplier gives one reason clearly more often than any other."""
    for s in {m.supplier for m in mails}:
        top = Counter(m.reason for m in mails if m.supplier == s).most_common(2)
        if len(top) > 1 and top[0][1] < CLEARLY * top[1][1]:
            return False
    return True


def late_reasons(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The usual excuse of each supplier."""
    facts = []
    for i, s in enumerate(w.suppliers):
        reason, n = _top([m.reason for m in mails if m.supplier == s])
        facts.append(Fact(f"reason{i}", f"The usual reason at {s} is {reason}.", reason))
        facts.append(Fact(f"reason{i}_count", f"{s} gave this reason about {n} times.", n))
    return facts


def dear_model(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The model that costs the most."""
    spent: dict[str, list[int]] = {}
    for r in rows:
        spent.setdefault(r.model, []).append(r.cost)
    worst = max(sorted(spent), key=lambda m: mean(spent[m]))
    others = mean(c for m, cs in spent.items() if m != worst for c in cs) if len(spent) > 1 else 0
    return [
        Fact("model", f"The {worst} is by far the most expensive model to repair.", worst),
        Fact("each", f"One visit for it costs about {mean(spent[worst]):.0f} dollars; for other models about {others:.0f}.", mean(spent[worst])),
        Fact("sum", f"Together its visits cost about {sum(spent[worst])} dollars.", sum(spent[worst])),
    ]


def moving_problem(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """Final companies only: the defect moves from one city to another."""
    name, n = _top([r.cause.name for r in rows])
    hits = sorted((r.month, r.city) for r in rows if r.cause.name == name)
    if len(hits) < 4:
        return []
    quarter = max(2, len(hits) // 4)
    first, _ = _top([c for _, c in hits[:quarter]])
    last, _ = _top([c for _, c in hits[-quarter:]])
    return [
        Fact("cause", f"The problem that moved is this one: {_describe(_by_name(rows)[name])}.", name),
        Fact("first", f"It appeared first in {first}.", first),
        Fact("last", f"The latest cases are in {last}.", last),
        Fact("count", f"There were about {n} cases.", n),
    ]


def quiet_cost(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """Final companies only: small payments that add up."""
    paid = [r.credit for r in rows if r.credit]
    return [
        Fact("what", "Small payments to customers for spoiled food add up unnoticed.", "food"),
        Fact("count", f"About {len(paid)} customers received such a payment.", len(paid)),
        Fact("sum", f"Together they cost about {sum(paid)} dollars.", sum(paid)),
    ]


def ceo_worries(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The big picture: the most important lesson of each kind."""
    pick = {
        "defect": repeat_cause(w, rows, mails)[:2],
        "repair": weak_repair(w, rows, mails)[:1],
        "supplier": late_supplier(w, rows, mails)[:1],
        "rule": broken_rule(w, rows, mails)[::2],
    }
    return [Fact(f"{k}_{f.key}", f.statement, f.value) for k, fs in pick.items() for f in fs]


def city_picture(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """One city: the main defect, its own second one, and the cost."""
    name, _ = _top([r.cause.name for r in rows])
    second, _ = _top([r.cause.name for r in rows if r.cause.name != name])
    causes = _by_name(rows)
    return [
        Fact("first", f"The most frequent defect is: {_describe(causes[name])}.", name),
        *([Fact("second", f"The second most frequent defect is: {_describe(causes[second])}.", second)] if second in causes else []),
        Fact("sum", f"The visits cost about {sum(r.cost for r in rows)} dollars together.", sum(r.cost for r in rows)),
    ]


def model_picture(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """One model: its typical complaint and cost."""
    symptom, n = _top([r.symptom for r in rows])
    return [
        Fact("symptom", f"The typical complaint is that {symptom}.", symptom),
        Fact("symptom_count", f"That was the complaint in about {n} of {len(rows)} visits.", n),
        Fact("sum", f"The visits cost about {sum(r.cost for r in rows)} dollars together.", sum(r.cost for r in rows)),
    ]


def supplier_picture(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """One supplier: how late, how often and why."""
    if not mails:
        return []
    reason, _ = _top([m.reason for m in mails])
    return [
        Fact("reason", f"The usual reason is {reason}.", reason),
        Fact("weeks", f"Deliveries are about {mean(m.weeks for m in mails):.0f} weeks late.", mean(m.weeks for m in mails)),
        Fact("count", f"It wrote about {len(mails)} times about late deliveries.", len(mails)),
    ]


def store_story(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """The three visits of one store."""
    return [Fact(f"job{r.job}", f"One unit, a {r.model}, had this defect: {_describe(r.cause)}.", r.document) for r in rows]


def one_visit(w: World, rows: Rows, mails: Mails) -> list[Fact]:
    """One detail from one report."""
    return [f for r in rows for f in (Fact("cause", f"The defect was: {_describe(r.cause)}.", r.cause.name), Fact("cost", f"The visit cost {r.cost} dollars.", r.cost))]


CLEARLY = 1.25  # the most frequent one must lead by this factor

WIDE = {
    repeat_cause: "What are the main reasons customers come back with the same problem?",
    many_faces: "Is there one problem that hides behind many different complaints?",
    growth: "Which technical problem has been growing this half-year, and how fast?",
    wrong_belief: "What do our stores believe is behind the breakdowns, and are they right?",
    weak_repair: "Which way of repairing is a waste of money, and what works better?",
    broken_rule: "Which of our own rules exists only on paper, and what happens instead?",
    late_supplier: "Which supplier hurts us the most with waiting times, and how badly?",
    ceo_worries: "What should worry the CEO most this half-year, and why?",
}
PRACTICE_ONLY = {
    late_reasons: "What usually lies behind the late deliveries of each of our suppliers?",
    dear_model: "Which model should we think about dropping because of its repair costs?",
}
FINAL_ONLY = {
    moving_problem: "How has our biggest technical problem spread from place to place?",
    quiet_cost: "Where are we losing money in small amounts that nobody adds up?",
}
SOLVERS: dict[str, Solve] = {
    f.__name__: f
    for f in (*WIDE, *PRACTICE_ONLY, *FINAL_ONLY, city_picture, model_picture, supplier_picture, store_story, one_visit)
}


def solve(w: World, kind: str, documents: set[str]) -> list[Fact]:
    """The facts that follow from these documents alone."""
    rows = [r for r in w.reports if r.document in documents]
    mails = [m for m in w.emails if m.document in documents]
    return SOLVERS[kind](w, rows, mails) if rows or mails else []


def width_of(count: int) -> int:
    """Group a number of documents into 1, 3, 10 or 30."""
    return 30 if count >= 24 else 10 if count >= 6 else 3 if count >= 2 else 1


def make_questions(w: World, per_width: int = 10) -> list[Question]:
    """Up to ``per_width`` questions for each width."""
    rng = random.Random(f"{w.name}-{w.documents[0].text}")
    reports = [r.document for r in w.reports]
    mails = [m.document for m in w.emails]
    memo = [d.key for d in w.documents if w.rule[0] in d.required]
    plans: list[tuple[str, str, list[str]]] = []
    for fn, text in {**WIDE, **(FINAL_ONLY if w.final else PRACTICE_ONLY)}.items():
        docs = {
            late_supplier: reports + mails,
            late_reasons: mails,
            broken_rule: reports + memo,
            ceo_worries: reports + mails + memo,
        }.get(fn, reports)
        plans.append((fn.__name__, text, docs))
    for c in w.cities:
        plans.append(("city_picture", f"What goes wrong with the fridges we sell in {c}, and what does it cost us?", [r.document for r in w.reports if r.city == c]))
    for m in w.models[:3]:
        plans.append(("model_picture", f"What do owners of the {m} typically complain about, and what does that cost us?", [r.document for r in w.reports if r.model == m]))
    for s in w.suppliers:
        plans.append(("supplier_picture", f"How reliable are the deliveries announced by {s}, and what is the usual reason for trouble?", [m.document for m in w.emails if m.supplier == s]))
    stores = sorted({(r.store, r.city) for r in w.reports})
    for store, city in rng.sample(stores, min(per_width, len(stores))):
        plans.append(("store_story", f"What was wrong with the units repaired for our {store} store in {city}?", [r.document for r in w.reports if r.store == store]))
    for r in rng.sample(w.reports, min(per_width, len(w.reports))):
        plans.append(("one_visit", f"What did the technician find on job {r.job}, and what did the visit cost?", [r.document]))
    out, used = [], Counter()
    for kind, text, docs in plans:
        width = width_of(len(docs))
        facts = solve(w, kind, set(docs))
        if not docs or not facts or used[width] >= per_width:
            continue
        if kind in ("late_reasons", "supplier_picture") and not has_usual_reason([m for m in w.emails if m.document in docs]):
            continue  # asks for the usual reason, but there is none
        used[width] += 1
        out.append(Question(f"q{len(out) + 1:02d}", kind, width, text, tuple(facts), tuple(docs)))
    return out
