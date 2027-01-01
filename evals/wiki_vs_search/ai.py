"""The AI connection: a pretend one for free runs, and a meter that enforces a limit."""

from __future__ import annotations

import json
import re
from typing import Protocol


class Ai(Protocol):
    """Anything that answers a prompt. ``role`` says what the call is for."""

    def ask(self, role: str, prompt: str) -> str:
        """Return the AI's text."""
        ...


class LimitReached(RuntimeError):
    """The next call could exceed the agreed limit, so it was not made."""


def tokens(text: str) -> int:
    """Rough token count, the same for every system: four characters each."""
    return (len(text) + 3) // 4


class Metered:
    """Counts tokens and refuses a call that could pass the limit."""

    REPLY_RESERVE = 1_000  # tokens kept free for the reply

    def __init__(self, ai: Ai, *, max_tokens: int) -> None:
        self.ai, self.max_tokens, self.used = ai, max_tokens, 0

    def ask(self, role: str, prompt: str) -> str:
        """Ask only if prompt and a normal reply still fit."""
        need = tokens(prompt)
        if self.used + need + self.REPLY_RESERVE > self.max_tokens:
            raise LimitReached(f"{self.used} tokens used, the next call needs about {need}")
        reply = self.ai.ask(role, prompt)
        self.used += need + tokens(reply)
        return reply


def words(text: str) -> set[str]:
    """Longer words of a text, for the pretend AI."""
    return set(re.findall(r"[a-z0-9]{4,}", text.lower()))


class PretendAi:
    """Free stand-in that compares words. It proves that the parts fit, not that answers are good."""

    def ask(self, role: str, prompt: str) -> str:
        """Give a simple, repeatable reply in the format of the real AI."""
        if role == "answer":
            question, _, text = prompt.partition("Documents:")
            wanted = words(question.rsplit("Question:", 1)[-1])
            lines = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
            lines.sort(key=lambda s: -len(wanted & words(s)))
            return json.dumps(lines[:8])
        if role == "judge":
            data = json.loads(prompt[prompt.rindex("\n{") :])
            said = words(" ".join(data["findings"].values()))
            hit = {k: int(len(words(v) & said) >= 0.6 * len(words(v))) for k, v in data["facts"].items()}
            return json.dumps({"facts": hit, "contradicting_findings": []})
        return "[]"


def json_from(reply: str, kind: type) -> object:
    """Read JSON from a reply, with or without a code fence. Anything else is an error."""
    text = re.sub(r"^```\w*\s*|\s*```$", "", reply.strip())
    try:
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            if kind is not list:
                # Sometimes the AI closes one bracket too many. Anything else behind the value is an error.
                value, end = json.JSONDecoder().raw_decode(text)
                if text[end:].strip(" \n\t}]"):
                    raise
                return _of_kind(value, kind, reply)
            # Sometimes the AI sends one list per line instead of one list.
            value = [item for line in text.splitlines() if line.strip() for item in json.loads(line)]
    except (json.JSONDecodeError, TypeError) as err:
        raise ValueError(f"the AI did not reply with JSON: {reply[:120]!r}") from err
    return _of_kind(value, kind, reply)


def _of_kind(value: object, kind: type, reply: str) -> object:
    """Refuse JSON of another type than expected."""
    if not isinstance(value, kind):
        raise ValueError(f"expected a JSON {kind.__name__}: {reply[:120]!r}")
    return value
