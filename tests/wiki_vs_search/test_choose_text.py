"""Which texts come first, and which parts of them are read."""

import json

from evals.wiki_vs_search.parts import best_parts, split_parts
from evals.wiki_vs_search.search import Hit, pretend_embed, strong_search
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


def test_every_part_says_which_text_it_comes_from() -> None:
    parts = split_parts("# Town\n\nIt has two shops.\n\n## Costs\n\n- One cost 5.\n- Two cost 7.", most=30)
    assert all(p.startswith("Town") for p in parts) and any("Two cost 7" in p for p in parts)


def test_nothing_is_lost_when_a_text_is_split() -> None:
    text = "Report 7, 1 May. " + " ".join(f"Sentence number {i}." for i in range(60)) + "\n\nLast words."
    joined = " ".join(split_parts(text))
    assert all(f"Sentence number {i}." in joined for i in range(60)) and "Last words." in joined


def test_the_useful_part_of_a_long_text_is_read() -> None:
    filler = "\n\n".join(f"The garden party number {i} was pleasant and had music and cake." for i in range(40))
    long = Hit("a", f"# Town\n\n{filler}\n\nRepair costs were 420 dollars.")
    found = best_parts([long], "What were the repair costs in dollars?", 150, pretend_embed)
    assert "420" in found and len(found) <= 150 * 4


def test_only_texts_near_the_top_are_considered() -> None:
    """Otherwise a small collection would be searched completely, which a large one never is."""
    hits = [Hit(str(i), f"Report {i}. " + "word " * 100) for i in range(9)] + [Hit("z", "repair costs 420 dollars")]
    assert "420" not in best_parts(hits, "repair costs dollars", 150, pretend_embed)
