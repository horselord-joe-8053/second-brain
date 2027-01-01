"""Tantivy keyword index: temp directory, no Postgres."""

from __future__ import annotations

import pytest

from pathlib import Path

from retail_brain.lexical_search import rebuild_active
from retail_brain.lexical_search.manual_tantivy_index import ManualTantivyLexicalIndex
from retail_brain.lexical_search.query_text import plain_query
from retail_brain.lexical_search.tantivy_index import TantivyLexicalIndex

ROWS = [
    ("T-1001", "Galaxy A15 battery drains by noon", "Galaxy A15 5G"),
    ("T-1002", "Galaxy A16 screen flicker", "Galaxy A16 5G"),
]


def test_search_returns_matching_ticket(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("RETAIL_LEXICAL_BACKEND", "tantivy")
    monkeypatch.setenv("RETAIL_LEXICAL_INDEX_PATH", str(tmp_path))
    rebuild_active(ROWS)
    ids = TantivyLexicalIndex(tmp_path / "tantivy").search_ids("battery drains", k=5)
    assert ids[0] == "T-1001"


def test_model_filter_excludes_other_model(tmp_path: Path) -> None:
    index = TantivyLexicalIndex(tmp_path / "tantivy")
    index.rebuild(ROWS)
    ids = index.search_ids("Galaxy", k=5, model_filter="Galaxy A16 5G")
    assert ids == ["T-1002"]


@pytest.mark.parametrize("query", ["Do the stores' beliefs match?", "the customer's fridge", "ice `inside` <now> - /yes/", "AND OR NOT ice", "'"])
def test_signs_in_a_question_do_not_break_the_search(tmp_path, query) -> None:
    index = TantivyLexicalIndex(tmp_path / "index")
    index.rebuild([("T1", "the stores said the customer's fridge has ice inside", "M1")])
    found = index.search_ids(query, k=5)
    assert found == (["T1"] if len(query) > 1 else [])


@pytest.mark.parametrize("query", ["Do the stores' beliefs match?", "the customer's fridge", "'"])
def test_manual_search_accepts_the_same_signs(tmp_path, query) -> None:
    index = ManualTantivyLexicalIndex(tmp_path / "manuals")
    index.rebuild([("C1", "the stores said the customer's fridge has ice inside", "B", "M1")])
    assert [i for i, _ in index.search_scored(query, k=5)] == (["C1"] if len(query) > 1 else [])


def test_part_numbers_and_codes_are_searched_as_before() -> None:
    assert plain_query("help: SM-A155 (v2.1) 5E/SE") == "help SM-A155 v2.1 5E/SE"
