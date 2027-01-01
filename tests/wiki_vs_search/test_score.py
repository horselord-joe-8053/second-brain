"""Scores: planted facts found, minus the effect of statements that contradict the facts."""

from evals.wiki_vs_search.score import Judgement, judge_answer, score
from evals.wiki_vs_search.questions import Fact

FACTS = [Fact("a", "The main cause is the door seal."), Fact("b", "It happened 20 times.")]


class Judge:
    """Pretend judge that gives fixed replies, the last one again and again, and keeps the prompt."""

    def __init__(self, *replies: str) -> None:
        self.replies, self.prompt, self.asked = list(replies), "", 0

    def ask(self, role: str, prompt: str) -> str:
        self.prompt, self.asked = prompt, self.asked + 1
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]


def test_all_facts_give_100_and_none_give_0() -> None:
    assert score(2, Judgement({"a", "b"}, 0)) == 100
    assert score(2, Judgement(set(), 0)) == 0


def test_a_contradiction_lowers_the_score() -> None:
    assert score(2, Judgement({"a", "b"}, 1)) == 200 / 3


def test_empty_answer_scores_0_without_asking_the_judge() -> None:
    j = Judge("must not be used")
    assert judge_answer("q", FACTS, [], j) == Judgement(set(), 0)
    assert j.prompt == ""


def test_only_eight_findings_reach_the_judge() -> None:
    j = Judge('{"facts": {"a": 1, "b": 0}, "contradicting_findings": []}')
    judge_answer("q", FACTS, [f"finding number {i}" for i in range(12)], j)
    assert "finding number 7" in j.prompt and "finding number 8" not in j.prompt


def test_every_fact_gets_its_own_verdict() -> None:
    j = Judge('```json\n{"facts": {"a": 1, "b": 0}, "contradicting_findings": [1, 99]}\n```')
    assert judge_answer("q", FACTS, ["one"], j) == Judgement({"a"}, 1)


def test_a_reply_without_a_verdict_for_every_fact_is_asked_again() -> None:
    """The judge once replied with finding numbers, which were silently counted as nothing found."""
    good = '{"facts": {"a": 1, "b": 1}, "contradicting_findings": []}'
    for bad in ('{"facts_found": [1, 4], "contradicting_findings": []}', '{"facts": {"a": 1}}',
                '{"facts": {"1": 1, "4": 1}, "contradicting_findings": []}'):
        j = Judge(bad, good)
        assert judge_answer("q", FACTS, ["one"], j) == Judgement({"a", "b"}, 0)
        assert j.asked == 2


def test_a_judge_that_never_follows_the_format_is_an_error_not_a_zero() -> None:
    import pytest

    with pytest.raises(ValueError):
        judge_answer("q", FACTS, ["one"], Judge('{"facts_found": [1]}'))


def test_unreadable_judge_reply_is_an_error_not_a_zero() -> None:
    import pytest

    with pytest.raises(ValueError):
        judge_answer("q", FACTS, ["one"], Judge("I think it is fine"))


def test_judge_does_not_learn_which_system_answered() -> None:
    j = Judge('{"facts": {"a": 0, "b": 0}, "contradicting_findings": []}')
    judge_answer("q", FACTS, ["one"], j)
    assert "wiki" not in j.prompt.lower() and "raw" not in j.prompt.lower()
