"""The question decides how the hybrid shares its space."""

import pytest

from evals.wiki_vs_search.search import Hit
from evals.wiki_vs_search.share import LEAST, fill_by_range, fill_by_score, fill_dial, fill_two_tails, how_big, wiki_share

WIKI = [Hit("w", "WIKI " * 2000, documents=3)]
REPORTS = [Hit("r", "REPORT " * 2000)]


class Ai:
    def __init__(self, *replies: str) -> None:
        self.replies, self.prompts = list(replies), []

    def ask(self, role: str, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.replies.pop(0)


def test_the_middle_of_three_numbers_counts() -> None:
    ai = Ai('{"score": 5}', '{"score": 1}', '{"score": 8}')
    assert how_big("Does sour milk always mean the same defect?", ai) == 5
    assert all("Does sour milk" in p for p in ai.prompts)


def test_unreadable_numbers_are_left_out_and_none_at_all_means_the_middle() -> None:
    assert how_big("?", Ai("no", '{"score": 9}', '{"score": 99}')) == 9
    assert how_big("?", Ai("no", "no", '{"score": "high"}')) == 5.5


@pytest.mark.parametrize(("score", "share"), [(1, LEAST), (5.5, 0.5), (10, 1 - LEAST)])
def test_the_share_slides_and_each_side_keeps_a_little(score: float, share: float) -> None:
    assert wiki_share(score) == pytest.approx(share)


def test_the_space_follows_the_score_and_the_limit_holds() -> None:
    sizes = []
    for score in (1, 5.5, 10):
        text = fill_by_score(WIKI, REPORTS, 550, score)
        assert len(text) <= 550 * 4
        assert "REPORT" in text
        sizes.append(text.count("WIKI"))
    assert 0 < sizes[0] < sizes[1] < sizes[2]


def test_the_larger_side_comes_first() -> None:
    assert fill_by_score(WIKI, REPORTS, 550, 9).index("WIKI") < fill_by_score(WIKI, REPORTS, 550, 9).index("REPORT")
    assert fill_by_score(WIKI, REPORTS, 550, 2).index("REPORT") < fill_by_score(WIKI, REPORTS, 550, 2).index("WIKI")


def test_space_that_one_side_does_not_need_goes_to_the_other() -> None:
    text = fill_by_score([Hit("w", "WIKI", documents=3)], REPORTS, 550, 10)
    assert len(text) > 500 * 4


@pytest.mark.parametrize(("score", "wiki", "reports"), [(3, False, True), (4, True, True), (7, True, True), (8, True, False)])
def test_ranges_use_one_side_at_the_ends_and_both_between(score: float, wiki: bool, reports: bool) -> None:
    text = fill_by_range(WIKI, REPORTS, 550, score)
    assert ("WIKI" in text, "REPORT" in text) == (wiki, reports)
    assert len(text) <= 550 * 4


@pytest.mark.parametrize(
    ("score", "wiki", "reports", "times"), [(1, False, True, 1), (3, False, True, 1), (4, True, True, 2), (7, True, True, 2), (8, True, False, 1)]
)
def test_two_tails_give_both_sides_their_full_space_in_the_middle(score: float, wiki: bool, reports: bool, times: int) -> None:
    text = fill_two_tails(WIKI, REPORTS, 550, score)
    assert ("WIKI" in text, "REPORT" in text) == (wiki, reports)
    assert 550 * 4 * times * 0.95 < len(text) <= 550 * 4 * times + 40


@pytest.mark.parametrize(("score", "low", "high"), [(1, 0, 0), (2, 0.08, 0.13), (5.5, 0.45, 0.52), (9, 0.85, 0.92), (10, 1, 1)])
def test_the_dial_goes_from_one_side_to_the_other(score: float, low: float, high: float) -> None:
    text = fill_dial(WIKI, REPORTS, 550, score)
    assert len(text) <= 550 * 4
    wiki, reports = len("WIKI ") * text.count("WIKI"), len("REPORT ") * text.count("REPORT")
    assert low <= wiki / (wiki + reports) <= high
