# Hermes app bootstrap

Kit for a **second Hermes agent**: same chat channels after cutover, different project backend.

**Agents:** read [`AGENTS.md`](./AGENTS.md) first.

## Document outline

1. [What this is](#what) — purpose in one screen.
2. [How Hermes talks to Second Brain](#how) — MCP plug, HTTP wiki.
3. [Same channels](#channels) — one live owner.
4. [Folders](#folders) — where to go next.
5. [Quick start](#quick) — Mac, then AWS.

---

<h2 id="what" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. What this is</h2>

Use this folder when you want another Hermes install (this Mac first, later an AWS box over SSH) that:

- can answer on the **same Telegram bot / WhatsApp number**, after the old gateway is stopped
- talks to a **different backend** (this Second Brain, or any HTTP API)

It ships checklists, templates, and scripts. It does **not** ship tokens or WhatsApp sessions.

---

<h2 id="how" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. How Hermes talks to Second Brain</h2>

Hermes is the chat agent. It does **not** mainly grep `brain/` by hand.

1. You message Telegram or WhatsApp.
2. The Hermes **gateway** receives the message.
3. Hermes calls **MCP tools** (stdio helpers listed in its config).
4. The `llm_wiki` MCP tool calls the **LLM Wiki HTTP API** on port `19828`.
5. A second MCP tool, `second_brain_fs`, can read files under `brain/<profile>/` when a wiki page is not enough.

**Short answer:** wiki knowledge goes through the **LLM Wiki MCP**, which itself uses the wiki **HTTP API**. The source/brain folders are on disk for compile + fallback reads.

---

<h2 id="channels" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Same channels</h2>

Two live Hermes gateways cannot share one Telegram token or one WhatsApp session. Plan a **cutover**: stop the old gateway, then start the new one. WhatsApp should be **re-paired** on the new host.

---

<h2 id="folders" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Folders</h2>

| Path | Who reads it |
|------|----------------|
| [`AGENTS.md`](./AGENTS.md) | Coding agent contract |
| [`AGENT_INVESTIGATION.md`](./AGENT_INVESTIGATION.md) | Verified wiring notes |
| [`channels/`](./channels/) | Telegram / WhatsApp cutover |
| [`backends/`](./backends/) | Wiki MCP vs generic HTTP |
| [`macos/`](./macos/) | Local Mac |
| [`aws/`](./aws/) | Headless SSH / systemd |
| [`scripts/`](./scripts/) | Numbered setup commands |
| [`templates/`](./templates/) | Example env + MCP YAML (no secrets) |

GitHub: [second-brain](https://github.com/horselord-joe-8053/second-brain) · [llm-wiki](https://github.com/horselord-joe-8053/llm-wiki)

---

<h2 id="quick" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. Quick start</h2>

```bash
git clone https://github.com/horselord-joe-8053/second-brain.git
cd second-brain
export HERMES_PROFILE=appbot
export BACKEND_KIND=second_brain_wiki
bash cursor_gen/hermes_app_bootstrap/scripts/00_preflight.sh
```

Then follow [`scripts/AGENTS.md`](./scripts/AGENTS.md). Pair WhatsApp only when the script asks.
