"""The made-up company: provable answers, no leaks, new patterns in the final test."""

import dataclasses
import random

import pytest

from evals.wiki_vs_search.check_world import check, facts_change, leaks, sound_company
from evals.wiki_vs_search.questions import make_questions
from evals.wiki_vs_search.world import make_world, reword

SEEDS = [1, 2, 3, 11, 12]


@pytest.mark.parametrize("final", [False, True])
@pytest.mark.parametrize("seed", SEEDS)
def test_size_and_spread(seed: int, final: bool) -> None:
    world = make_world(seed, final=final)
    questions = make_questions(world)
    assert len(world.documents) == 120
    widths = [q.width for q in questions]
    assert {w: widths.count(w) for w in (1, 3, 10, 30)} == {1: 10, 3: 10, 10: 10, 30: 10}
    noise = [d for d in world.documents if d.noise]
    assert 0.3 <= len(noise) / 120 <= 0.42


def test_documents_have_150_to_500_words() -> None:
    for seed in SEEDS:
        for d in make_world(seed).documents:
            assert 150 <= len(d.text.split()) <= 500, (d.key, len(d.text.split()))


def test_same_seed_same_company_other_seed_other_facts() -> None:
    a, b, c = make_world(1), make_world(1), make_world(2)
    assert a == b and make_questions(a) == make_questions(b)
    fa = {f.statement for q in make_questions(a) for f in q.facts}
    fc = {f.statement for q in make_questions(c) for f in q.facts}
    assert len(fa & fc) < 0.5 * len(fa)


@pytest.mark.parametrize("final", [False, True])
@pytest.mark.parametrize("seed", SEEDS)
def test_whole_company_is_sound(seed: int, final: bool) -> None:
    world, questions = sound_company(seed, final=final)
    assert check(world, questions) == [] and world.final is final
    assert len({q.key for q in questions}) == len(questions) == 40


def test_an_unsound_company_is_skipped(monkeypatch) -> None:
    from evals.wiki_vs_search import check_world

    first = make_world(5000)
    real = check_world.check
    monkeypatch.setattr(check_world, "check", lambda w, q: ["bad"] if w == first else real(w, q))
    assert sound_company(5)[0] != first


def test_every_fact_can_be_read_in_the_documents() -> None:
    world = make_world(1)
    d = next(d for d in world.documents if not d.noise)
    broken = dataclasses.replace(d, text=d.text.replace(d.required[0], "something"))
    docs = tuple(broken if x.key == d.key else x for x in world.documents)
    problems = check(dataclasses.replace(world, documents=docs), make_questions(world))
    assert any(d.key in p for p in problems)


def test_a_document_that_states_the_pattern_is_noticed() -> None:
    world = make_world(1)
    d = world.documents[0]
    told = dataclasses.replace(d, text=d.text + " Overall, the most common cause is the seal.")
    assert leaks(told) and not leaks(d)


def test_half_the_documents_give_another_answer_to_wide_questions() -> None:
    world, questions = sound_company(1)
    rng = random.Random(0)
    for q in questions:
        if q.width >= 10:
            half = set(rng.sample(q.documents, len(q.documents) // 2))
            assert facts_change(world, q, half), q.text


class Writer:
    """Pretend AI that rewords with a given function."""

    def __init__(self, change) -> None:
        self.change = change

    def ask(self, role: str, prompt: str) -> str:
        return self.change(prompt.split("TEXT:\n", 1)[1])


def test_rewording_is_kept_only_if_all_facts_survive() -> None:
    d = next(d for d in make_world(1).documents if not d.noise)
    good = reword(d, Writer(lambda t: "New opening words. " + t))
    assert good.text.startswith("New opening words.")
    assert reword(d, Writer(lambda t: t.replace(d.required[0], "it"))) == d
    assert reword(d, Writer(lambda t: t + " This is the most common cause overall.")) == d
    assert reword(d, Writer(lambda t: "")) == d


def test_final_companies_have_patterns_that_practice_never_shows() -> None:
    kinds = {f: {q.kind for s in SEEDS for q in make_questions(make_world(s, final=f))} for f in (0, 1)}
    assert len(kinds[1] - kinds[0]) >= 2


def test_questions_do_not_contain_their_answers() -> None:
    world = make_world(1)
    for q in make_questions(world):
        if q.width >= 10:
            assert world.main_cause.name not in q.text


def test_no_question_asks_for_a_usual_reason_when_there_is_none() -> None:
    from collections import Counter

    for size in ("trial", "full"):
        world, questions = sound_company(1, size=size)
        for q in questions:
            if q.kind not in ("supplier_picture", "late_reasons"):
                continue
            mails = [m for m in world.emails if m.document in q.documents]
            for supplier in {m.supplier for m in mails}:
                top = Counter(m.reason for m in mails if m.supplier == supplier).most_common(2)
                assert len(top) == 1 or top[0][1] >= 1.25 * top[1][1], (size, q.text)
    assert any(q.kind == "supplier_picture" for q in questions)  # the large company keeps them
