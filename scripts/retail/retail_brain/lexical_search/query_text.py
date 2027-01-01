"""Turns a question into text that Tantivy's query language accepts."""

import re


def plain_query(text: str) -> str:
    """Keep the words, without signs such as quotes and colons that mean something to Tantivy.

    Hyphens, dots and slashes stay inside words, so part numbers such as SM-A155 are found as before.
    AND, OR and NOT become small, because in capitals they are commands. Empty if no word is left.
    """
    found = re.findall(r"\w+(?:[-./]\w+)*", text)
    return " ".join(w.lower() if w in {"AND", "OR", "NOT", "IN"} else w for w in found)
