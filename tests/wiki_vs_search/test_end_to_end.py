"""The whole test in small: 12 documents, 4 questions, pretend AI, no cost."""

import json

import pytest

from evals.wiki_vs_search import run
from evals.wiki_vs_search.ai import LimitReached, Metered, PretendAi


def test_12_documents_and_4_questions_give_a_report(tmp_path) -> None:
    report = run.main(["--pretend", "--tiny", "--out", str(tmp_path)])
    assert report["documents"] == 12 and report["questions"] == 4
    assert set(report["systems"]) == set(run.SYSTEMS)
    assert report["verdict"]["answer"] in {"true", "false", "too close to call"}
    assert report["pretend"] is True
    rows = [json.loads(x) for x in (tmp_path / "answers.jsonl").read_text().splitlines()]
    assert len(rows) == 4 * len(run.SYSTEMS)
    assert max(r["score"] for r in rows) > 0


def test_a_stopped_run_continues_without_asking_again(tmp_path) -> None:
    run.main(["--pretend", "--tiny", "--out", str(tmp_path)])
    path = tmp_path / "answers.jsonl"
    lines = path.read_text().splitlines()
    path.write_text("\n".join(lines[:-2]) + "\n" + lines[-1][:20])  # one missing, one cut off
    again = run.main(["--pretend", "--tiny", "--out", str(tmp_path)])
    assert again["new_answers"] == 2
    assert len(path.read_text().splitlines()) == len(lines)


def test_other_settings_do_not_reuse_old_answers(tmp_path) -> None:
    run.main(["--pretend", "--tiny", "--out", str(tmp_path)])
    with pytest.raises(SystemExit):
        run.main(["--pretend", "--tiny", "--limit", "24000", "--out", str(tmp_path)])


def test_spending_limit_stops_before_the_limit() -> None:
    ai = Metered(PretendAi(), max_tokens=50)
    with pytest.raises(LimitReached):
        ai.ask("answer", "word " * 400)
    assert ai.used == 0


def test_real_ai_is_refused_in_this_phase(tmp_path) -> None:
    with pytest.raises(SystemExit):
        run.main(["--tiny", "--out", str(tmp_path)])


def test_every_answer_says_which_texts_were_read(tmp_path) -> None:
    run.main(["--pretend", "--tiny", "--out", str(tmp_path)])
    rows = [json.loads(line) for line in (tmp_path / "answers.jsonl").read_text().splitlines()]
    assert all(r["read"] for r in rows if r["text_tokens"])
    assert any(k.startswith("wiki/") for r in rows if r["system"] == "wiki_strong" for k in r["read"])
