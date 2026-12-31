"""The pass rules, fixed in the plan before any result existed."""

from evals.wiki_vs_search.verdict import Pair, decide


def pairs(gains: dict[str, list[float]], width: int = 30) -> list[Pair]:
    """One wide question per gain; direct search always scores 40."""
    return [Pair(c, width, 40.0 + g, 40.0) for c, gs in gains.items() for g in gs]


def test_clear_gain_in_every_company_is_true() -> None:
    v = decide(pairs({"a": [20, 25] * 10, "b": [18, 22] * 10, "c": [15, 30] * 10}))
    assert v.answer == "true" and v.low > 0 and v.mean_gain >= 10


def test_no_gain_is_false() -> None:
    assert decide(pairs({c: [-2, 2] * 10 for c in "abc"})).answer == "false"


def test_small_certain_gain_is_false_because_it_does_not_matter() -> None:
    assert decide(pairs({c: [4, 6] * 10 for c in "abc"})).answer == "false"


def test_unsteady_gain_is_too_close() -> None:
    assert decide(pairs({c: [-60, 80] * 5 for c in "abc"})).answer == "too close to call"


def test_gain_missing_in_one_company_is_not_true() -> None:
    v = decide(pairs({"a": [40, 41] * 10, "b": [40, 41] * 10, "c": [-1, 0] * 10}))
    assert v.answer == "too close to call"


def test_exactly_ten_points_counts_as_true() -> None:
    assert decide(pairs({c: [10.0] * 20 for c in "abc"})).answer == "true"


def test_with_five_companies_four_must_gain() -> None:
    good = {c: [30, 31] * 10 for c in "abcd"}
    assert decide(pairs({**good, "e": [-1, 0] * 10})).answer == "true"
    three = {c: [40, 41] * 10 for c in "abc"}
    assert decide(pairs({**three, "d": [-1, 0] * 10, "e": [-1, 0] * 10})).answer != "true"


def test_only_wide_questions_count() -> None:
    narrow = pairs({c: [90] * 20 for c in "abc"}, width=1)
    assert decide(narrow + pairs({c: [-2, 2] * 10 for c in "abc"})).answer == "false"


def test_no_wide_questions_is_an_error() -> None:
    import pytest

    with pytest.raises(ValueError):
        decide(pairs({"a": [1.0]}, width=3))
