"""The paid AI connection (OpenAI), with a spending limit in US dollars.

The key comes from the environment variable OPENAI_API_KEY and is never saved or printed.
Prices: https://developers.openai.com/api/docs/pricing, read on 1 January 2027.
"""

from __future__ import annotations

import json
import ssl
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path

from .ai import LimitReached, tokens

ANSWER_MODEL = "gpt-5.6-luna"
JUDGE_MODEL = "gpt-5.6-terra"  # another, stronger model checks the answers
EMBED_MODEL = "text-embedding-3-small"  # the same as in the wiki app
PRICES = {  # US dollars per million tokens: in, out
    ANSWER_MODEL: (0.20, 1.20),
    JUDGE_MODEL: (2.00, 12.00),
    EMBED_MODEL: (0.02, 0.0),
}
MOST_OUTPUT = 4_000  # tokens per reply, including the model's thinking
EMBED_BATCH = 100

Send = Callable[[str, dict, str], tuple[int, dict]]


def cost(model: str, into: int, out: int) -> float:
    """Price of one call."""
    price_in, price_out = PRICES[model]
    return (into * price_in + out * price_out) / 1_000_000


class Budget:
    """Money spent so far, kept in a file so that a continued run has the same limit."""

    def __init__(self, limit: float, file: Path) -> None:
        self.limit, self.file, self.lock = limit, file, threading.Lock()
        self.spent = float(json.loads(file.read_text())["usd"]) if file.exists() else 0.0

    def reserve(self, most: float) -> None:
        """Refuse a call that could pass the limit."""
        if self.spent + most > self.limit:
            raise LimitReached(f"{self.spent:.2f} of {self.limit:.2f} USD spent; the next call could cost {most:.3f}")

    def charge(self, usd: float) -> None:
        """Record what a call really cost."""
        with self.lock:
            self.spent += usd
            self.file.write_text(json.dumps({"usd": self.spent}))


def certificates() -> ssl.SSLContext:
    """Normal certificate checks. Python from python.org finds no certificates on a Mac by itself."""
    context = ssl.create_default_context()
    if not context.cert_store_stats()["x509_ca"] and Path("/etc/ssl/cert.pem").exists():
        context.load_verify_locations("/etc/ssl/cert.pem")
    return context


def send_http(path: str, body: dict, key: str) -> tuple[int, dict]:
    """One request to OpenAI. A network problem counts as a busy server."""
    request = urllib.request.Request(
        f"https://api.openai.com/v1/{path}",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=300, context=certificates()) as reply:
            return reply.status, json.load(reply)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, {}
    except OSError as e:
        return 503, {"error": {"message": str(getattr(e, "reason", e))}}


class OpenAi:
    """Asks the real models. The judge is another model than the one that answers."""

    def __init__(self, budget: Budget, *, key: str, send: Send = send_http, wait: Callable[[float], None] = time.sleep) -> None:
        self.budget, self.key, self.send, self.wait = budget, key, send, wait
        self.vectors: dict[str, list[float]] = {}

    def _call(self, path: str, body: dict) -> dict:
        """Send, and try again only if the server was busy."""
        for attempt in range(5):
            status, data = self.send(path, body, self.key)
            if status == 200:
                return data
            if status != 429 and status < 500:
                break
            self.wait(2**attempt)
        message = str((data.get("error") or {}).get("message") or "")[:200]
        raise RuntimeError(f"OpenAI replied with {status}: {message}".replace(self.key, "<key>"))

    def ask(self, role: str, prompt: str) -> str:
        """One question, one reply."""
        model = JUDGE_MODEL if role == "judge" else ANSWER_MODEL
        self.budget.reserve(cost(model, int(tokens(prompt) * 1.2), MOST_OUTPUT))
        data = self._call(
            "chat/completions",
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_completion_tokens": MOST_OUTPUT,
                "reasoning_effort": "low",
            },
        )
        used = data["usage"]
        self.budget.charge(cost(model, used["prompt_tokens"], used["completion_tokens"]))
        choice = data["choices"][0]
        if choice.get("finish_reason") == "length":
            raise RuntimeError(f"the reply to '{role}' was cut off at {MOST_OUTPUT} tokens")
        text = str(choice["message"].get("content") or "").strip()
        if not text:
            raise RuntimeError(f"the reply to '{role}' was empty")
        return text

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Vectors in the order of ``texts``. Each text is paid once per run."""
        new = [t for t in dict.fromkeys(texts) if t not in self.vectors]
        for i in range(0, len(new), EMBED_BATCH):
            batch = new[i : i + EMBED_BATCH]
            self.budget.reserve(cost(EMBED_MODEL, int(sum(map(tokens, batch)) * 1.2), 0))
            data = self._call("embeddings", {"model": EMBED_MODEL, "input": batch})
            self.budget.charge(cost(EMBED_MODEL, data["usage"]["prompt_tokens"], 0))
            for item in data["data"]:
                self.vectors[batch[item["index"]]] = item["embedding"]
        return [self.vectors[t] for t in texts]


def estimate(documents: int, document_tokens: int, questions: int, limit: int) -> float:
    """Rough cost in US dollars of one company: building the wiki, asking and judging.

    Assumptions: building takes 40,000 tokens in and 12,000 out per document, all text limits
    are filled, and a reply with its thinking takes 1,500 tokens.
    """
    build = documents * cost(ANSWER_MODEL, 40_000, 12_000)
    strong = 2 * 3 * cost(ANSWER_MODEL, 3_000, 1_500)
    answers = 4 * cost(ANSWER_MODEL, limit, 1_500) + cost(ANSWER_MODEL, document_tokens, 1_500)
    judging = 5 * cost(JUDGE_MODEL, 1_500, 1_500)
    return build + questions * (strong + answers + judging)
