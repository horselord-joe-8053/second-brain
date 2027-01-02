"""Reading what the AI sends back for a search."""

import pytest

from evals.wiki_vs_search.ai import json_from
from evals.wiki_vs_search.search import PASSAGE, PREVIEW, Hit, preview, strong_search


def test_several_lists_in_one_reply_are_joined() -> None:
    assert json_from('["one"]\n["two", "three"]', list) == ["one", "two", "three"]


LONG = "# Heron House\n\n" + "The house has four rooms and a garden. " * 12 + "\n\nOn 3 June a life jacket was missing from the boat.\n\n" + "The heating was serviced. " * 20


def test_preview_shows_the_passage_that_fits_the_question() -> None:
    shown = preview("Who reported the missing life jacket?", LONG)
    assert shown.startswith("# Heron House")
    assert "a life jacket was missing" in shown
    assert len(shown) <= PREVIEW + PASSAGE + 10


def test_preview_of_a_short_text_is_the_text() -> None:
    assert preview("anything", "Two visits, 95 euros.") == "Two visits, 95 euros."


def test_preview_adds_nothing_when_no_passage_fits() -> None:
    assert preview("Which invoices are overdue?", LONG) == LONG[:PREVIEW]


def test_preview_ignores_words_that_every_question_has() -> None:
    assert preview("What was the and of in it?", LONG) == LONG[:PREVIEW]


def test_ordering_sees_the_fitting_passage_unless_switched_off() -> None:
    asked: list[str] = []

    class Ai:
        def ask(self, role: str, prompt: str) -> str:
            asked.append(prompt if role == "order" else "")
            return "[0]" if role == "order" else "[]"

    class Side:
        def search(self, query: str) -> list[Hit]:
            return [Hit("heron", LONG), Hit("other", "Something else.")]

    strong_search(Side(), "Who reported the missing life jacket?", Ai(), passages=False)
    assert "life jacket was missing" not in asked[-1]
    strong_search(Side(), "Who reported the missing life jacket?", Ai())
    assert "life jacket was missing" in asked[-1]


def test_a_bracket_too_many_at_the_end_is_ignored() -> None:
    assert json_from('["sent twice"]]', list) == ["sent twice"]
    assert json_from('{"facts": {"a": 1}, "contradicting_findings": []}}', dict) == {
        "facts": {"a": 1},
        "contradicting_findings": [],
    }


@pytest.mark.parametrize("reply", ['{"facts": {"a": 1}', '{"a": 1} {"a": 0}', '{"a": 1} or not', "no"])
def test_a_reply_that_is_cut_off_or_says_more_is_still_an_error(reply: str) -> None:
    with pytest.raises(ValueError):
        json_from(reply, dict)


def test_ordering_can_see_whole_texts() -> None:
    asked: list[str] = []

    class Ai:
        def ask(self, role: str, prompt: str) -> str:
            asked.append(prompt if role == "order" else "")
            return "[0]" if role == "order" else "[]"

    class Side:
        def search(self, query: str) -> list[Hit]:
            return [Hit("heron", LONG)]

    strong_search(Side(), "Who reported the missing life jacket?", Ai(), whole_texts=True)
    assert LONG in asked[-1]


def test_every_chunk_can_name_its_document(tmp_path) -> None:
    """A part of a manual often does not say which product it is about."""
    from evals.wiki_vs_search.search import RawSearch, pretend_embed

    texts = {"ge-user-guide": "Press the pad. " * 300, "other-guide": "Turn the knob. " * 300}
    plain = RawSearch(texts, pretend_embed, tmp_path / "plain")
    named = RawSearch(texts, pretend_embed, tmp_path / "named", named=True)
    assert len(named.rows) == len(plain.rows) > 2
    assert all(r["text"].startswith("From: ge user guide\n\nPress") for r in named.rows if r["chunk_id"].startswith("ge"))
    assert not any("From:" in r["text"] for r in plain.rows)
    assert named.search("ge user guide")[0].key.startswith("ge-user-guide#")
