"""Creates a made-up fridge retailer from a seed: a table of facts, and documents that show it.

Each document shows one small piece. What the company should learn from them is
never written down; it follows only from many pieces together.
"""

from __future__ import annotations

import dataclasses
import random
import re
from dataclasses import dataclass

from . import phrases as P
from .ai import Ai

SIZES = {  # stores (3 reports each), supplier emails, unrelated documents
    "tiny": (4, 0, 0),
    "trial": (8, 6, 9),
    "full": (16, 24, 47),
}
AGGREGATE = re.compile(
    r"most common|overall|in total|across (all|the|our) stores|pattern|trend|majority|on average|"
    r"main cause|every store|again and again|root cause|most of (the|our)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Report:
    """One repair visit."""

    document: str
    job: int
    month: int
    city: str
    store: str
    model: str
    symptom: str
    belief: str | None
    cause: P.Cause
    fix: str
    quick: bool
    returned: bool
    weeks_back: int
    supplier: str
    wait: int
    broke_rule: bool
    cost: int
    credit: int


@dataclass(frozen=True)
class Email:
    """One late delivery."""

    document: str
    supplier: str
    city: str
    weeks: int
    reason: str


@dataclass(frozen=True)
class Document:
    """A text, and the phrases in it that carry facts."""

    key: str
    title: str
    text: str
    required: tuple[str, ...]
    noise: bool = False


@dataclass(frozen=True)
class World:
    """One company."""

    name: str
    final: bool
    main_cause: P.Cause
    belief: str
    rule: tuple[str, str, str]
    cities: tuple[str, ...]
    models: tuple[str, ...]
    suppliers: tuple[str, ...]
    reports: tuple[Report, ...]
    emails: tuple[Email, ...]
    documents: tuple[Document, ...]


def _spread(rng: random.Random, items: tuple, count: int) -> list:
    """Every item equally often, in random order."""
    out = [items[i % len(items)] for i in range(count)]
    rng.shuffle(out)
    return out


def _reports(rng: random.Random, stores: int, w: dict, final: bool) -> list[Report]:
    """Repair visits with planted patterns. Each city has its own second problem."""
    count = stores * 3
    streets = rng.sample(P.STREETS, stores)
    places = [(w["cities"][i * len(w["cities"]) // stores], streets[i]) for i in range(stores) for _ in range(3)]
    causes: list[P.Cause] = []
    for city, second in zip(w["cities"], w["second"], strict=True):
        here = sum(c == city for c, _ in places)
        n_main, n_second = round(here * 5 / 12), round(here * 4 / 12)
        rest = [w["rest"][i % len(w["rest"])] for i in rng.sample(range(5), here - n_main - n_second)]
        block = [w["main"]] * n_main + [second] * n_second + rest
        rng.shuffle(block)
        causes += block
    main_rows = [i for i, c in enumerate(causes) if c is w["main"]]
    # The main problem grows month by month. In final companies it also moves from city to city.
    n = len(main_rows)
    months_main = sorted(min(5, int(6 * ((k + 1) / (n + 1)) ** 0.45)) for k in range(n))
    order = main_rows[:] if final else rng.sample(main_rows, n)
    month = dict(zip(order, months_main, strict=True))
    n_quick = round(n * 0.7)
    quick = set(rng.sample(main_rows, n_quick))
    back = set(rng.sample(sorted(quick), round(n_quick * 0.85)))
    others = [i for i in range(count) if i not in month]
    back |= set(rng.sample(others, max(1, count // 16)))
    models = _spread(rng, w["models"], count)
    believed = set(rng.sample(range(count), count // 2))
    broke = set(rng.sample(range(count), round(count * 0.62)))
    credits = set(rng.sample(range(count), round(count * 0.45))) if final else set()
    flat = _spread(rng, tuple(range(6)), len(others))
    month.update(dict(zip(others, flat, strict=True)))
    sign = {m: s for m, s in zip(w["models"], rng.sample(P.SYMPTOMS, len(w["models"])), strict=True)}
    signed = {m: set(rng.sample([i for i in range(count) if models[i] == m], round(models.count(m) / 2))) for m in w["models"]}
    jobs = rng.sample(range(1000, 9999), count)
    out = []
    for i, ((city, street), cause) in enumerate(zip(places, causes, strict=True)):
        m = models[i]
        symptom = sign[m] if i in signed[m] else rng.choice([s for s in P.SYMPTOMS if s != sign[m]])
        supplier = w["bad_parts"] if cause is w["main"] else rng.choice(w["suppliers"])
        base = 6 if supplier == w["late"] else 1
        out.append(
            Report(
                document="",
                job=jobs[i],
                month=month[i],
                city=city,
                store=street,
                model=m,
                symptom=symptom,
                belief=w["belief"] if i in believed else None,
                cause=cause,
                fix=cause.quick_fix if i in quick else cause.real_fix,
                quick=i in quick,
                returned=i in back,
                weeks_back=rng.randint(2, 4),
                supplier=supplier,
                wait=base + rng.randint(0, 1),
                broke_rule=i in broke,
                cost=rng.randrange(170, 230) if m == w["dear"] else rng.randrange(70, 120),
                credit=rng.randrange(40, 90, 5) if i in credits else 0,
            )
        )
    return out


def _fill(rng: random.Random, core: list[str], filler: tuple[str, ...], least: int) -> str:
    """Mix sentences that carry facts with everyday ones until the text is long enough."""
    extra = rng.sample(filler, len(filler))
    body = core[:]
    while len(" ".join(body).split()) < least and extra:
        body.insert(rng.randint(1, len(body)), extra.pop())
    third = max(1, len(body) // 3)
    return "\n\n".join(" ".join(body[i : i + third]) for i in range(0, len(body), third))


def _report_document(rng: random.Random, key: str, r: Report, rule: tuple[str, str, str]) -> Document:
    """Write one service report."""
    say = rng.choice
    cause = say(r.cause.wordings)
    day = rng.randint(1, 28)
    core = [
        say((f"Job {r.job}, {day} {P.MONTHS[r.month]}.", f"Service report for job {r.job}, visit on {day} {P.MONTHS[r.month]}.")),
        say((f"I visited a customer of our {r.store} store in {r.city}, who owns a {r.model}.", f"The unit is a {r.model}, sold by the {r.store} store in {r.city}.")),
        say((f"The customer said that {r.symptom}.", f"The reason for the call was that {r.symptom}.")),
    ]
    if r.belief:
        core.append(say((f"The store had blamed {r.belief}, but I checked that and ruled it out.", f"On the phone the store put it down to {r.belief}. That was not it.")))
    core += [
        say((f"After opening the unit I saw that {cause}.", f"When I looked closer, {cause}.")),
        say((f"I {r.fix}.", f"To solve it, I {r.fix}.")),
        say((f"The part involved was made by {r.supplier}, and a spare took {r.wait} weeks to arrive.", f"We waited {r.wait} weeks for the spare from {r.supplier}, who also made the original part.")),
        say((f"According to the papers, {r_text(r, rule)}.", f"The customer remembered that {r_text(r, rule)}.")),
        f"The visit cost us {r.cost} dollars.",
    ]
    if r.credit:
        core.append(f"The customer received {r.credit} dollars from us for spoiled food.")
    if r.returned:
        core.append(say((f"Added later: the customer called again after {r.weeks_back} weeks with the same trouble.", f"Note from the office: same complaint again {r.weeks_back} weeks later.")))
    else:
        core.append(say(("Added later: no further calls from this customer.", "Note from the office: the customer is satisfied and has not called since.")))
    required = [cause, r.symptom, r.fix, r.city, r.store, r.model, r.supplier, str(r.job), f"{r.cost} dollars", f"{r.wait} weeks", P.MONTHS[r.month], r_text(r, rule)]
    required += [r.belief] if r.belief else []
    required += [f"{r.credit} dollars"] if r.credit else []
    required += [f"{r.weeks_back} weeks"] if r.returned else []
    return Document(key, f"Service report {r.job}", _fill(rng, core, P.REPORT_FILLER, 190), tuple(required))


def r_text(r: Report, rule: tuple[str, str, str]) -> str:
    """What the report says about the delivery rule."""
    return rule[1] if r.broke_rule else rule[2]


def _email_document(rng: random.Random, key: str, e: Email) -> Document:
    """Write one supplier email."""
    order = rng.randrange(20000, 99999)
    core = [
        f"Dear colleagues, this is about order {order} for your warehouse in {e.city}.",
        rng.choice((f"The delivery will reach you {e.weeks} weeks later than agreed.", f"We are sorry to say that the goods arrive {e.weeks} weeks late.")),
        rng.choice((f"The reason is {e.reason}.", f"This time we were held up by {e.reason}.")),
        f"Kind regards, {e.supplier}.",
    ]
    text = _fill(rng, core[:3], P.EMAIL_FILLER, 160) + "\n\n" + core[3]
    return Document(key, f"Email about order {order}", text, (e.city, f"{e.weeks} weeks", e.reason, e.supplier))


def _noise_document(rng: random.Random, key: str, topic: str, city: str) -> Document:
    """Write one everyday document without any useful fact."""
    lines = list(P.NOISE[topic])
    rng.shuffle(lines)
    closing = rng.sample(P.NOISE_CLOSING, len(P.NOISE_CLOSING))
    body = [f"{topic}, news for the team in {city}.", *lines]
    while len(" ".join(body).split()) < 155 and closing:
        body.append(closing.pop())
    extra = rng.sample(P.EMAIL_FILLER[:3], 2)
    while len(" ".join(body).split()) < 155 and extra:
        body.append(extra.pop())
    return Document(key, f"{topic} in {city}", "\n\n".join((" ".join(body[:5]), " ".join(body[5:]))), (), noise=True)


def make_world(seed: int, *, final: bool = False, size: str = "full") -> World:
    """Create a company. The same seed always gives the same one."""
    rng = random.Random(f"{seed}-{final}-{size}")
    stores, n_emails, n_noise = SIZES[size]
    cities = tuple(rng.sample(P.CITIES, max(1, stores // 4)))
    models = tuple(rng.sample(P.MODELS, max(1, stores // 4)))
    suppliers = tuple(rng.sample(P.SUPPLIERS, 3))
    causes = rng.sample(P.CAUSES, len(P.CAUSES))
    w = {
        "cities": cities,
        "models": models,
        "suppliers": suppliers,
        "main": causes[0],
        "second": causes[1 : 1 + len(cities)],
        "rest": causes[5:],
        "bad_parts": suppliers[0],
        "late": suppliers[1],
        "belief": rng.choice(P.BELIEFS),
        "dear": rng.choice(models),
    }
    rule = rng.choice(P.RULES)
    reports = _reports(rng, stores, w, final)
    reasons = dict(zip(suppliers, rng.sample(P.REASONS, 3), strict=True))
    emails = []
    for i in range(n_emails):
        s = suppliers[i % 3]
        usual = i // 3 < round(n_emails / 3 * 0.65)
        reason = reasons[s] if usual else rng.choice([x for x in P.REASONS if x != reasons[s]])
        weeks = (6 if s == w["late"] else 1) + rng.randint(0, 1)
        emails.append(Email("", s, rng.choice(cities), weeks, reason))
    # Keys say nothing about the content, so file names cannot help either side.
    total = len(reports) + len(emails) + n_noise + (1 if n_emails else 0)
    keys = [f"doc-{i:03d}" for i in range(1, total + 1)]
    rng.shuffle(keys)
    reports = [dataclasses.replace(r, document=keys.pop()) for r in reports]
    emails = [dataclasses.replace(e, document=keys.pop()) for e in emails]
    documents = [_report_document(rng, r.document, r, rule) for r in reports]
    documents += [_email_document(rng, e.document, e) for e in emails]
    if n_emails:
        core = [f"To all store managers. A reminder of a rule that has been in the handbook since last year: {rule[0]}.", "Please print this page and hang it in the storeroom.", "New colleagues should read it on their first day."]
        documents.append(Document(keys.pop(), "Reminder for store managers", _fill(rng, core, P.EMAIL_FILLER, 160), (rule[0],)))
    topics = _spread(rng, tuple(P.NOISE), n_noise)
    documents += [_noise_document(rng, keys.pop(), t, rng.choice(cities)) for t in topics]
    documents.sort(key=lambda d: d.key)
    return World(rng.choice(P.COMPANIES), final, w["main"], w["belief"], rule, cities, models, suppliers, tuple(reports), tuple(emails), tuple(documents))


def keeps_facts(d: Document, text: str) -> bool:
    """True if every phrase that carries a fact is still there, and nothing is given away."""
    low = " ".join(text.lower().split())
    return bool(low) and all(r.lower() in low for r in d.required) and not AGGREGATE.search(text)


def reword(d: Document, ai: Ai) -> Document:
    """Let an AI make the text more natural. Keep the original if a fact got lost."""
    text = ai.ask(
        "reword",
        "Rewrite this office document so that it sounds like a different real person wrote it. "
        "Keep the length. Do not add conclusions. Keep these phrases exactly as they are: "
        + "; ".join(d.required)
        + f"\nTEXT:\n{d.text}",
    ).strip()
    return dataclasses.replace(d, text=text) if keeps_facts(d, text) else d
