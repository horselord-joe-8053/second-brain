"""Which texts come first, and how the space is shared between them."""

import json

from evals.wiki_vs_search.answer import fill_hybrid, fill_summaries_first, fill_text
from evals.wiki_vs_search.search import Hit, strong_search
from evals.wiki_vs_search.wiki_app import WikiSearch


class Ai:
    """Keeps the prompts of the ordering step."""

    def __init__(self) -> None:
        self.orders: list[str] = []

    def ask(self, role: str, prompt: str) -> str:
        if role == "order":
            self.orders.append(prompt)
            return "[0]"
        return "[]"


class Side:
    def __init__(self, *hits: Hit) -> None:
        self.hits = list(hits)

    def search(self, query: str) -> list[Hit]:
        return self.hits


class Client:
    """One wiki page that names three documents, one that names none."""

    pages = {
        "wiki/a.md": '---\ntitle: "A"\nsources: ["x.md", "y.md", "z.md"]\n---\nText A',
        "wiki/b.md": "Text B without a header",
    }

    def search(self, query: str, *, limit: int) -> list[dict]:
        return [{"path": p} for p in self.pages]

    def read(self, path: str) -> str:
        return self.pages[path]


def test_wiki_hits_know_how_many_documents_they_combine() -> None:
    assert [h.documents for h in WikiSearch(Client()).search("q")] == [3, 1]


def test_the_ordering_step_sees_which_texts_combine_documents() -> None:
    ai = Ai()
    strong_search(Side(Hit("a", "Text A", 3), Hit("b", "Text B")), "q", ai, combined=True)
    assert "(combines 3 documents) Text A" in ai.orders[0] and "1: Text B" in ai.orders[0]


def test_without_combined_texts_the_prompt_is_the_same_as_before() -> None:
    """Original documents never combine others, so the other side must not change."""
    old, new = Ai(), Ai()
    strong_search(Side(Hit("b", "Text B")), "q", old)
    strong_search(Side(Hit("b", "Text B")), "q", new, combined=True)
    assert old.orders == new.orders


def page(name: str, documents: int = 3) -> Hit:
    return Hit(name, f"# {name}\n\nSummary of {name}.\n\n## Details\n\n" + f"Detail of {name}. " * 60, documents)


def test_summaries_of_several_pages_come_before_the_details_of_one() -> None:
    text = fill_summaries_first([page("A"), page("B"), page("C")], 200)
    assert all(f"Summary of {n}." in text for n in "ABC")
    assert text.index("Summary of C.") < text.index("Detail of A.")
    assert len(text) <= 200 * 4


def test_a_text_about_one_case_is_read_whole_and_in_its_place() -> None:
    """Only pages that combine documents start with a summary of their own."""
    one = Hit("doc", "Report 7.\n\nThe pipe leaked.\n\nIt cost 5 dollars.")
    text = fill_summaries_first([one, page("A")], 200)
    assert text.index("It cost 5 dollars.") < text.index("Summary of A.")


def test_details_follow_in_search_order_without_repeating_the_summary() -> None:
    text = fill_summaries_first([page("A"), page("B")], 2000)
    assert text.count("Summary of A.") == 1 and text.index("Detail of A.") < text.index("Detail of B.")


def test_without_combined_pages_nothing_changes() -> None:
    hits = [Hit("a", "Text A\n\nmore"), Hit("b", "Text B\n\nmore")]
    assert fill_summaries_first(hits, 50) == fill_text(hits, 50)


def test_a_hybrid_takes_summaries_from_the_wiki_and_everything_else_from_the_originals():
    """A wiki page about one document only repeats the original, so it gets no space."""
    wiki = [
        Hit("w1", "# Town\n\nThree visits, 300 dollars.\n\nLong details.", 3),
        Hit("w2", "# Report 7\n\nOne visit.\n\nMore.", 1),
        Hit("w3", "# Maker\n\nLate twice.\n\nLong details.", 2),
    ]
    raw = [Hit("r1", "The original report 7."), Hit("r2", "The original report 9.")]
    text = fill_hybrid(wiki, raw, 500)
    assert [text.index(s) for s in ("300 dollars", "Late twice", "original report 7", "original report 9")] == sorted(
        text.index(s) for s in ("300 dollars", "Late twice", "original report 7", "original report 9")
    )
    assert "One visit" not in text and "Long details" not in text


def test_the_summaries_of_a_hybrid_leave_room_for_the_originals():
    """Never more than a fixed number of summaries, and never more than half of the space."""
    wiki = [Hit(f"w{i}", f"# Page {i}\n\n" + "word " * 200, 2) for i in range(5)]
    text = fill_hybrid(wiki, [Hit("r1", "original " * 400)], 400)
    assert len(text) <= 1_620
    assert text.count("original") > 80


class Asks:
    """Keeps the request for the order and gives no new searches."""

    def __init__(self) -> None:
        self.ordering = ""

    def ask(self, role: str, prompt: str) -> str:
        if role != "order":
            return "[]"
        self.ordering = prompt
        return "[0]"


class Many:
    """A wiki with so many pages that the last one would not be looked at."""

    def search(self, query: str) -> list[Hit]:
        pages = [Hit(f"p{i}", f"# Page {i}", 2) for i in range(30)]
        return [*pages, Hit("wiki/overview.md", "# Overview", 8, whole=True)]


def test_the_page_about_everything_is_named_as_such_and_always_considered() -> None:
    """Otherwise a question about the whole is answered from the page about one thing."""
    ai = Asks()
    strong_search(Many(), "How often did it fail?", ai, combined=True)
    assert "(covers ALL 8 documents)" in ai.ordering
    assert "names nothing in particular" in ai.ordering


def test_without_an_overview_the_rule_about_it_is_left_out() -> None:
    """The request stays as it was in earlier experiments."""
    ai = Asks()

    class Few:
        def search(self, query: str) -> list[Hit]:
            return [Hit("p", "# Page", 2)]

    strong_search(Few(), "x", ai, combined=True)
    assert "names nothing in particular" not in ai.ordering


def test_the_page_about_everything_is_left_out_for_a_detail() -> None:
    ai = Asks()
    hits = strong_search(Many(), "What was wrong with the life jacket?", ai, combined=True, detail=True)
    assert not any(h.whole for h in hits)
    assert "covers ALL" not in ai.ordering


def test_the_prompt_has_no_rule_about_details_and_the_overview() -> None:
    ai = Asks()
    strong_search(Many(), "How often did a repair fail?", ai, combined=True)
    assert "comes first" in ai.ordering
    assert "comes last" not in ai.ordering
