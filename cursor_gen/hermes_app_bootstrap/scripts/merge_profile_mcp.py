#!/usr/bin/env python3.12
"""Write a quoted mcp_servers block into a Hermes profile config.yaml.

Used by 05_wire_backend.sh for BACKEND_KIND=second_brain_wiki.
Does not print tokens. Creates a minimal config if the profile file is missing keys.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

START = "# --- hermes_app_bootstrap mcp_servers ---"
END = "# --- end hermes_app_bootstrap mcp_servers ---"


def quote_arg(value: str) -> str:
    """Quote MCP args Hermes/PyYAML reject as plain scalars."""
    if value.startswith("-") or value.startswith("@") or " " in value or "@" in value:
        return f'"{value}"'
    return value


def mcp_block(mcp_js: str, brain_root: str) -> str:
    """Return the managed mcp_servers YAML subtree."""
    lines = [
        START,
        "mcp_servers:",
        "  llm_wiki:",
        "    command: node",
        "    args:",
        f"      - {quote_arg(mcp_js)}",
        "    env:",
        '      LLM_WIKI_API_TOKEN: "${LLM_WIKI_API_TOKEN}"',
        '      LLM_WIKI_API_BASE_URL: "${LLM_WIKI_API_BASE_URL}"',
        "  second_brain_fs:",
        "    command: npx",
        "    args:",
        '      - "-y"',
        f"      - {quote_arg('@modelcontextprotocol/server-filesystem')}",
        f"      - {quote_arg(brain_root)}",
        END,
    ]
    return "\n".join(lines) + "\n"


def strip_managed(text: str) -> str:
    """Remove a previous managed MCP block if present."""
    if START not in text:
        return text.rstrip() + "\n"
    before = text.split(START, 1)[0].rstrip()
    tail = text.split(START, 1)[1]
    after = tail.split(END, 1)[1] if END in tail else ""
    return (before + "\n" + after.lstrip("\n")).rstrip() + "\n"


def main() -> int:
    """Merge MCP wiring into HERMES_CONFIG using MCP_JS and BRAIN_ROOT."""
    config_path = Path(os.environ["HERMES_CONFIG"])
    mcp_js = os.environ["MCP_JS"]
    brain_root = os.environ["BRAIN_ROOT"]
    if not Path(mcp_js).is_file():
        print(f"merge_profile_mcp: missing MCP entry {mcp_js}", file=sys.stderr)
        return 1
    text = config_path.read_text(encoding="utf-8") if config_path.is_file() else ""
    new_text = strip_managed(text).rstrip() + "\n\n" + mcp_block(mcp_js, brain_root)
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(new_text, encoding="utf-8")
    print(f"merge_profile_mcp: updated {config_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
