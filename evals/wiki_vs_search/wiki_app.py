"""The wiki side: asks the running LLM Wiki app, which uses its own search and links."""

from __future__ import annotations

from typing import Any, Protocol

from .search import PER_SEARCH, Hit


class WikiClient(Protocol):
    """The part of ``LlmWikiHttpClient`` that is used here."""

    def search(self, query: str, *, limit: int) -> list[dict[str, Any]]:
        """The app's hits, best first."""
        ...

    def read(self, path: str) -> str:
        """One page."""
        ...


class WikiSearch:
    """Keeps the order of the app and returns whole pages."""

    def __init__(self, client: WikiClient) -> None:
        self.client = client

    def search(self, query: str) -> list[Hit]:
        """Ask the app, then read every page it names."""
        paths = [str(h["path"]) for h in self.client.search(query, limit=PER_SEARCH)]
        return [Hit(p, self.client.read(p)) for p in paths]
