"""Reading what the AI sends back for a search."""

from evals.wiki_vs_search.ai import json_from


def test_several_lists_in_one_reply_are_joined() -> None:
    assert json_from('["one"]\n["two", "three"]', list) == ["one", "two", "three"]
