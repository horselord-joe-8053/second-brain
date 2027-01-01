"""The wiki side: asks the running LLM Wiki app, which uses its own search and links.

The app itself creates the project and builds the wiki. This module only puts documents
into the project, checks that each one got a page, and reads the app's hits.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Protocol

import yaml

from .search import PER_SEARCH, Hit
from .world import Document

_RETAIL = str(Path(__file__).resolve().parents[2] / "scripts" / "retail")
if _RETAIL not in sys.path:
    sys.path.insert(0, _RETAIL)

from retail_brain.answer_manuals import WikiUnavailable  # noqa: E402

API = "http://127.0.0.1:19828/api/v1"
LISTS = {"index.md", "log.md"}  # the app lists every page here; they hold no knowledge of their own
OVERVIEW = "wiki/overview.md"  # made from all documents; the app leaves it out of its similarity search


class AppNotReady(RuntimeError):
    """The app or its project cannot be used. The run must stop, not score zeros."""


class WikiClient(Protocol):
    """The part of ``LlmWikiHttpClient`` that is used here."""

    def search(self, query: str, *, limit: int) -> list[dict[str, Any]]:
        """The app's hits, best first."""
        ...

    def read(self, path: str) -> str:
        """One page."""
        ...


def _body(page: str) -> str:
    """A page without its technical header. The header would fill what the strong search looks at first."""
    parts = re.split(r"^---[ \t]*$", page, maxsplit=2, flags=re.MULTILINE)
    return (parts[2] if len(parts) == 3 and not parts[0].strip() else page).strip()


class WikiSearch:
    """Keeps the order of the app and returns whole pages, without headers and lists."""

    def __init__(self, client: WikiClient) -> None:
        self.client = client

    def search(self, query: str) -> list[Hit]:
        """Ask the app, then read every page it names."""
        try:
            paths = [str(h["path"]) for h in self.client.search(query, limit=PER_SEARCH)]
            pages = {p: self.client.read(p) for p in paths if Path(p).name not in LISTS}
            pages.setdefault(OVERVIEW, self._overview())
            hits = [Hit(p, _body(text), max(1, len(_sources(text))), whole=p == OVERVIEW) for p, text in pages.items()]
            return [h for h in hits if h.key != OVERVIEW or h.documents > 1]
        except WikiUnavailable as e:
            raise AppNotReady(f"LLM Wiki did not answer a search: {e}") from e

    def _overview(self) -> str:
        """The page about everything. A wiki without one is fine."""
        try:
            return self.client.read(OVERVIEW)
        except (WikiUnavailable, KeyError):
            return ""


def check_running(api: str = API) -> dict[str, Any]:
    """Return the app's state, or stop with a clear message."""
    try:
        with urllib.request.urlopen(f"{api}/health", timeout=5) as reply:
            return json.load(reply)
    except (OSError, ValueError) as e:
        raise AppNotReady(f"LLM Wiki is not running at {api}. Start it first. ({e})") from e


def add_documents(project: Path, documents: Iterable[Document]) -> None:
    """Put the documents into a new project. The app then builds the wiki."""
    if not (project / "schema.md").is_file():
        raise AppNotReady(f"{project} is not a wiki project; create the project in the app first")
    sources = project / "raw" / "sources"
    if any(sources.iterdir()):
        raise AppNotReady(f"{sources} already holds documents; use a new project")
    for d in documents:
        (sources / f"{d.key}.md").write_text(d.text, encoding="utf-8")


def _sources(text: str) -> set[str]:
    """File names of the documents that a page with text says it is based on."""
    parts = text.split("---", 2)
    if len(parts) < 3 or not parts[2].strip():
        return set()
    # Only this field is read: the app writes titles such as "Job 1: Mini" without quotes,
    # which is not valid YAML, so reading the whole header would lose good pages.
    field = re.search(r"^sources:[^\n]*(?:\n[ \t]*-[^\n]*)*", parts[1], re.MULTILINE)
    listed = (yaml.safe_load(field.group()) or {}).get("sources") or [] if field else []
    return {Path(str(s)).name for s in ([listed] if isinstance(listed, str) else listed)}


def unbuilt_documents(project: Path) -> list[str]:
    """Documents without a source page. Anything in this list means the build failed."""
    built: set[str] = set()
    for page in (project / "wiki" / "sources").rglob("*.md"):
        built |= _sources(page.read_text(encoding="utf-8"))
    return sorted(p.name for p in (project / "raw" / "sources").rglob("*.md") if p.name not in built)


def pages_through_links(client: WikiClient, query: str, limit: int = 3) -> dict[str, list[str]]:
    """Hits that the app added because another hit links to them, with the titles of those hits.

    The limit is small, so that a page is not found by its words anyway.
    """
    try:
        hits = client.search(query, limit=limit)
    except WikiUnavailable as e:
        raise AppNotReady(f"LLM Wiki did not answer a search: {e}") from e
    return {str(h["path"]): list(h["graphRelatedTo"]) for h in hits if h.get("graphRelatedTo")}


def live_check(project: Path, client: WikiClient, queries: list[str]) -> dict[str, Any]:
    """Check a small built project: every document has a page, and links bring in further pages."""
    missing = unbuilt_documents(project)
    linked = {q: found for q in queries if (found := pages_through_links(client, q))}
    return {
        "documents": len(list((project / "raw" / "sources").rglob("*.md"))),
        "without_page": missing,
        "through_links": linked,
        "ok": not missing and bool(linked),
    }
