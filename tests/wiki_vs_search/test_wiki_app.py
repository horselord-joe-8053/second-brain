"""The wiki side: order, a clear stop when the app is off, and no document that disappears."""

from __future__ import annotations

from pathlib import Path

import pytest

from evals.wiki_vs_search.answer import fill_text
from evals.wiki_vs_search.wiki_app import (
    AppNotReady,
    WikiSearch,
    add_documents,
    check_running,
    live_check,
    pages_through_links,
    unbuilt_documents,
)
from evals.wiki_vs_search.world import make_world

from retail_brain.answer_manuals import LlmWikiHttpClient

NOBODY = "http://127.0.0.1:9/api/v1"  # a port where nothing listens


class App:
    """Returns pages in an order that is not alphabetical."""

    pages = {"wiki/b.md": "bbbb " * 40, "wiki/a.md": "aaaa " * 40, "wiki/c.md": "cccc " * 40}

    def search(self, query: str, *, limit: int) -> list[dict]:
        return [{"path": p} for p in self.pages][:limit]

    def read(self, path: str) -> str:
        return self.pages[path]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A folder as the app creates it."""
    for d in ("raw/sources", "wiki/sources", "wiki/concepts"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "schema.md").write_text("# Wiki Schema\n")
    return tmp_path


def test_order_of_the_app_is_kept_within_the_limit() -> None:
    hits = WikiSearch(App()).search("anything")
    assert [h.key for h in hits] == ["wiki/b.md", "wiki/a.md", "wiki/c.md"]
    text = fill_text(hits, 75)
    assert len(text) // 4 <= 75
    assert text.index("bbbb") < text.index("aaaa") and "cccc" not in text


def test_app_that_is_off_stops_the_run_with_a_clear_message() -> None:
    with pytest.raises(AppNotReady, match="LLM Wiki is not running"):
        check_running(NOBODY)
    with pytest.raises(AppNotReady, match="LLM Wiki"):
        WikiSearch(LlmWikiHttpClient("any", api_base=NOBODY, token="", timeout=2)).search("anything")


def test_documents_go_into_a_folder_made_by_the_app(project: Path) -> None:
    world = make_world(1, size="tiny")
    add_documents(project, world.documents)
    assert len(list((project / "raw/sources").glob("*.md"))) == len(world.documents)
    text = (project / "raw/sources" / f"{world.documents[0].key}.md").read_text()
    assert text == world.documents[0].text  # exactly what direct search gets, so no title
    with pytest.raises(AppNotReady, match="already"):
        add_documents(project, world.documents)


def test_a_folder_not_made_by_the_app_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AppNotReady, match="create the project in the app"):
        add_documents(tmp_path, make_world(1, size="tiny").documents)


@pytest.mark.parametrize("sources", ['["doc-001.md"]', "\n  - doc-001.md", '\n  - "raw/sources/doc-001.md"'])
def test_every_document_needs_its_own_source_page(project: Path, sources: str) -> None:
    for key in ("doc-001", "doc-002"):
        (project / f"raw/sources/{key}.md").write_text("text")
    assert unbuilt_documents(project) == ["doc-001.md", "doc-002.md"]
    (project / "wiki/sources/any-name.md").write_text(f"---\ntype: source\ntitle: Report for Job 1: a title with a colon\nsources: {sources}\ntags: [x]\n---\nA page.\n")
    # A concept page does not count, and neither does an empty source page.
    (project / "wiki/concepts/x.md").write_text('---\nsources: ["doc-002.md"]\n---\nA page.\n')
    (project / "wiki/sources/empty.md").write_text('---\nsources: ["doc-002.md"]\n---\n')
    assert unbuilt_documents(project) == ["doc-002.md"]


def test_a_page_found_only_through_a_link_is_recognized() -> None:
    class Linked(App):
        def search(self, query: str, *, limit: int) -> list[dict]:
            return [{"path": "wiki/b.md"}, {"path": "wiki/a.md", "graphRelatedTo": ["Page B"]}]

    assert pages_through_links(Linked(), "anything") == {"wiki/a.md": ["Page B"]}
    assert pages_through_links(App(), "anything") == {}


def test_live_check_reports_what_is_missing(project: Path) -> None:
    (project / "raw/sources/doc-001.md").write_text("text")
    report = live_check(project, App(), ["anything"])
    assert report == {"documents": 1, "without_page": ["doc-001.md"], "through_links": {}, "ok": False}


def test_hits_are_pages_as_a_reader_sees_them() -> None:
    from retail_brain.answer_manuals import FixtureWikiClient

    page = "---\ntype: entity\ntitle: Northtown\ntags: [fridge]\n" + "related: [x]\n" * 40 + "---\n\n# Northtown\n\nThe fridge broke."
    pages = {"wiki/entities/northtown.md": page, "wiki/index.md": "fridge list", "wiki/log.md": "fridge log"}
    hits = WikiSearch(FixtureWikiClient(pages)).search("fridge")
    assert [h.key for h in hits] == ["wiki/entities/northtown.md"]  # lists and logs hold no knowledge
    assert hits[0].text == "# Northtown\n\nThe fridge broke."  # the strong search orders by the first 300 signs


class WithOverview(App):
    """Has an overview page that no search finds."""

    def __init__(self, text: str) -> None:
        self.text = text

    def read(self, path: str) -> str:
        return self.text if path == "wiki/overview.md" else super().read(path)


def test_the_overview_is_always_offered_last() -> None:
    """A question that names nothing finds no page by its words, but the overview may answer it."""
    page = '---\ntype: overview\nsources: ["a.md", "b.md", "c.md"]\n---\n\n# Overview\n\nOne repair failed.'
    hits = WikiSearch(WithOverview(page)).search("how often did it fail?")
    assert [h.key for h in hits][-1] == "wiki/overview.md"
    assert hits[-1].documents == 3 and hits[-1].whole
    assert "One repair failed" in hits[-1].text


def test_an_empty_overview_is_not_offered() -> None:
    """The app creates the page as a template without sources."""
    hits = WikiSearch(WithOverview("---\ntype: overview\n---\n\n# Overview\n\n<!-- Write here -->")).search("x")
    assert "wiki/overview.md" not in [h.key for h in hits]
