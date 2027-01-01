"""The real AI connection, tested with replies that are made up here. Nothing is sent or paid."""

from __future__ import annotations

import json

import pytest

from evals.wiki_vs_search import run
from evals.wiki_vs_search.ai import LimitReached
from evals.wiki_vs_search.real_ai import Budget, OpenAi, certificates

KEY = "test-key-not-real"


def chat(text: str, into: int = 1000, out: int = 500, stop: str = "stop") -> tuple[int, dict]:
    """A reply in OpenAI's shape."""
    return 200, {
        "choices": [{"message": {"content": text}, "finish_reason": stop}],
        "usage": {"prompt_tokens": into, "completion_tokens": out},
    }


class Wire:
    """Records requests and returns prepared replies."""

    def __init__(self, *replies: tuple[int, dict]) -> None:
        self.replies, self.sent = list(replies), []

    def __call__(self, path: str, body: dict, key: str) -> tuple[int, dict]:
        self.sent.append((path, body))
        return self.replies.pop(0)


def make(wire: Wire, tmp_path, usd: float = 1.0) -> OpenAi:
    return OpenAi(Budget(usd, tmp_path / "spent.json"), key=KEY, send=wire, wait=lambda s: None)


def test_judge_is_another_model_and_no_temperature_is_sent(tmp_path) -> None:
    wire = Wire(chat("[]"), chat("{}"))
    ai = make(wire, tmp_path)
    ai.ask("answer", "hello")
    ai.ask("judge", "hello")
    (_, first), (_, second) = wire.sent
    assert first["model"] != second["model"]
    assert all("temperature" not in b and "max_tokens" not in b and b["max_completion_tokens"] for b in (first, second))


def test_real_usage_is_charged_and_survives_a_restart(tmp_path) -> None:
    ai = make(Wire(chat("[]", into=1_000_000, out=100_000)), tmp_path)
    ai.ask("answer", "hello")
    assert ai.budget.spent == pytest.approx(0.20 + 0.12)  # gpt-5.6-luna: 0.20 and 1.20 per million
    assert Budget(1.0, tmp_path / "spent.json").spent == pytest.approx(0.32)


def test_call_that_could_pass_the_limit_is_not_sent(tmp_path) -> None:
    wire = Wire()
    with pytest.raises(LimitReached):
        make(wire, tmp_path, usd=0.001).ask("answer", "hello")
    assert wire.sent == []


def test_busy_server_is_asked_again_but_a_wrong_request_is_not(tmp_path) -> None:
    wire = Wire((429, {}), (503, {}), chat("fine"))
    assert make(wire, tmp_path).ask("answer", "hello") == "fine"
    with pytest.raises(RuntimeError, match="400") as err:
        make(Wire((400, {"error": {"message": "bad"}})), tmp_path).ask("answer", "hello")
    assert KEY not in str(err.value)


@pytest.mark.parametrize("reply", [chat(""), chat("[1, 2", stop="length")])
def test_cut_off_or_empty_reply_is_an_error_not_a_zero(tmp_path, reply) -> None:
    ai = make(Wire(reply), tmp_path)
    with pytest.raises(RuntimeError, match="cut off|empty"):
        ai.ask("answer", "hello")
    assert ai.budget.spent > 0  # it was still paid


def test_embeddings_keep_their_order_and_are_paid_once(tmp_path) -> None:
    data = [{"index": 1, "embedding": [2.0]}, {"index": 0, "embedding": [1.0]}]
    wire = Wire((200, {"data": data, "usage": {"prompt_tokens": 10}}))
    ai = make(wire, tmp_path)
    assert ai.embed(["a", "b"]) == [[1.0], [2.0]]
    assert ai.embed(["b", "a"]) == [[2.0], [1.0]]
    assert len(wire.sent) == 1


def test_real_run_needs_a_limit_a_key_and_the_wiki_folder(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    for extra in ([], ["--max-usd", "1"], ["--max-usd", "1", "--wiki-root", str(tmp_path)]):
        with pytest.raises(SystemExit):
            run.main(["--real", "--size", "trial", "--out", str(tmp_path / "o"), *extra])
    assert not (tmp_path / "o" / "answers.jsonl").exists()


def test_estimate_costs_nothing_and_names_a_price(tmp_path) -> None:
    report = run.main(["--estimate", "--size", "trial"])
    assert report["documents"] == 40 and report["questions"] == 12
    assert 0 < report["usd"] < 5
    assert json.dumps(report)


def test_reworded_documents_are_saved_checked_and_used(tmp_path) -> None:
    world, _ = run.pick_company(1, "trial")

    class Writer:
        def ask(self, role: str, prompt: str) -> str:
            return "Well, here it is. " + prompt.rsplit("TEXT:\n", 1)[1]

    file = tmp_path / "practice-1.json"
    changed = run.write_documents(world, Writer(), file)
    assert changed == 40
    again, questions = run.pick_company(1, "trial", texts=file)
    assert all(d.text.startswith("Well, here it is.") for d in again.documents)
    assert len(questions) == 12 and again.reports == world.reports
    assert [q.text for q in questions] == [q.text for q in run.pick_company(1, "trial")[1]]


def test_saved_documents_that_lost_a_fact_are_refused(tmp_path) -> None:
    world, _ = run.pick_company(1, "trial")
    file = tmp_path / "practice-1.json"
    file.write_text(json.dumps({d.key: "nothing left" for d in world.documents}))
    with pytest.raises(SystemExit):
        run.pick_company(1, "trial", texts=file)


def test_certificates_are_found_and_checked() -> None:
    context = certificates()
    assert context.cert_store_stats()["x509_ca"] > 0
    assert context.check_hostname and context.verify_mode.name == "CERT_REQUIRED"
