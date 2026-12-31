"""Both sides get the same AI, question splitting, text limit and answer limit."""

from evals.wiki_vs_search.answer import ANSWER_WORDS, answer, fill_text, tokens
from evals.wiki_vs_search.search import Hit, strong_search


class Recorder:
    """Pretend AI that records every request."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def ask(self, role: str, prompt: str) -> str:
        self.calls.append((role, prompt))
        return {"split": '["part one", "part two"]', "more": '["part three"]', "order": "[]"}.get(
            role, '["' + "word " * 400 + '"]'
        )


class Side:
    """A searcher with its own texts; records the queries it receives."""

    def __init__(self, name: str) -> None:
        self.name, self.queries = name, []

    def search(self, query: str) -> list[Hit]:
        self.queries.append(query)
        return [Hit(f"{self.name}{i}", f"text {i} " * 50) for i in range(5)]


def test_strong_search_sends_the_same_searches_to_both_sides() -> None:
    raw, wiki = Side("x"), Side("y")
    a, b = Recorder(), Recorder()
    strong_search(raw, "the question", a)
    strong_search(wiki, "the question", b)
    assert raw.queries == wiki.queries == ["the question", "part one", "part two", "part three"]
    assert [r for r, _ in a.calls] == [r for r, _ in b.calls]


def test_text_limit_holds_and_is_used_fully() -> None:
    hits = [Hit(str(i), f"text {i} " + "abcd " * 1000) for i in range(20)]
    text = fill_text(hits, 8000)
    assert 7900 <= tokens(text) <= 8000


def test_no_double_text() -> None:
    assert fill_text([Hit("a", "same"), Hit("a", "same")], 100).count("same") == 1


def test_answer_limit_is_the_same_for_everyone() -> None:
    found = answer("q", "text", Recorder())
    assert sum(len(f.split()) for f in found) <= ANSWER_WORDS == 200


def test_answer_prompt_does_not_name_the_side() -> None:
    ai = Recorder()
    answer("q", fill_text([Hit("wiki/concepts/a.md", "body")], 100), ai)
    assert "wiki" not in ai.calls[0][1]


def test_reordering_by_the_ai_is_used_and_loses_nothing() -> None:
    class Orders(Recorder):
        def ask(self, role: str, prompt: str) -> str:
            return "[3, 1]" if role == "order" else "[]"

    hits = strong_search(Side("x"), "the question", Orders())
    assert [h.key for h in hits] == ["x3", "x1", "x0", "x2", "x4"]
