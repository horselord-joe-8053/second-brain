# AGENTS.md — Hermes app bootstrap

**Read this file first.** Then read [`README.md`](./README.md) for the human map.

This kit prepares a **new Hermes agent** that can own Telegram / WhatsApp and call a **project backend**. It does **not** clone secrets. Canonical Second Brain wiring stays in the GitHub repo.

## Document outline

1. [Mission](#mission) — what “done” means.
2. [Hard rules](#hard-rules) — channels, secrets, one live owner.
3. [How this Second Brain is wired today](#how-wired) — MCP + HTTP, not a raw folder walk.
4. [Read order](#read-order) — which file to open next.
5. [Default run](#default-run) — local Mac, then AWS.
6. [Human gates](#human-gates) — QR, tokens, cutover.
7. [Done checks](#done-checks) — smoke that must pass.

---

<h2 id="mission" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Mission</h2>

Stand up Hermes profile **`${HERMES_PROFILE:-appbot}`** so that:

1. The CLI is installed and `hermes doctor` runs.
2. The profile has its own `~/.hermes/profiles/<name>/` home (config, `.env`, memory).
3. Messaging channels are configured **only after** the previous owner is stopped.
4. The backend is attached by contract: **MCP tools** and/or **HTTP APIs**.
5. A smoke test proves: gateway up, channel reply, backend reachable.

Repo the other agent can clone:

- Second Brain: `https://github.com/horselord-joe-8053/second-brain`
- LLM Wiki (needed only for the Second Brain wiki backend): `https://github.com/horselord-joe-8053/llm-wiki`

---

<h2 id="hard-rules" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Hard rules</h2>

1. **One live owner per channel.** The same Telegram bot token cannot be polled by two gateways. The same WhatsApp linked-device session cannot run on two hosts. See [`channels/AGENTS.md`](./channels/AGENTS.md).
2. **Never copy secrets into this kit or into git.** Tokens, WhatsApp `session/`, `auth.json`, and `.env` stay on the host under `~/.hermes/`.
3. **Do not `--clone-channels`.** A new profile starts without the source profile’s bots. Copy tokens only during an explicit cutover.
4. **Do not start the new gateway while the old gateway still holds the same bots.**
5. **Quote YAML scalars that start with `@`.** Unquoted `@modelcontextprotocol/...` breaks Hermes config parse.
6. **Do not print secret values** in logs, chat, or smoke output.
7. **WhatsApp re-pair on the new host.** Do not copy `~/.hermes/whatsapp/session` across machines.
8. If a step needs a phone QR scan or a token paste, **stop and ask the human**.

---

<h2 id="how-wired" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. How this Second Brain is wired today</h2>

Hermes does **not** treat `brain/` as a plain source tree it walks by default.

| Layer | What it is | How Hermes uses it |
|-------|------------|--------------------|
| Channels | Telegram bot + WhatsApp Baileys bridge | `hermes gateway` |
| Tool plug | MCP (stdio processes listed in `mcp_servers:`) | Hermes calls named tools |
| Wiki brain | LLM Wiki HTTP API `127.0.0.1:19828/api/v1` | `llm_wiki` MCP wraps that HTTP API |
| File fallback | `brain/<profile>/` on disk | `second_brain_fs` MCP (filesystem) |
| Recipe | Skills under `harness/second-brain/skills/` | `query-brain`: wiki search → read → cite |

So: **MCP is the plug. HTTP is the wiki engine behind `llm_wiki`.** Filesystem MCP is the L2 raw-extract fallback. Details: [`AGENT_INVESTIGATION.md`](./AGENT_INVESTIGATION.md).

A **different project** can skip LLM Wiki. Give Hermes either:

- a small MCP server, or
- a skill that calls that project’s HTTP API (`BACKEND_BASE_URL`).

See [`backends/AGENTS.md`](./backends/AGENTS.md).

---

<h2 id="read-order" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Read order</h2>

1. This file.
2. [`AGENT_INVESTIGATION.md`](./AGENT_INVESTIGATION.md) — verified topology.
3. [`channels/AGENTS.md`](./channels/AGENTS.md) — same Telegram / WhatsApp, one owner.
4. [`backends/AGENTS.md`](./backends/AGENTS.md) — pick `second_brain_wiki` or `http_api`.
5. Host file: [`macos/AGENTS.md`](./macos/AGENTS.md) or [`aws/AGENTS.md`](./aws/AGENTS.md).
6. [`scripts/AGENTS.md`](./scripts/AGENTS.md) — run the numbered scripts.

---

<h2 id="default-run" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. Default run</h2>

From the Second Brain repo root, after clone:

```bash
export HERMES_PROFILE=appbot
export BACKEND_KIND=second_brain_wiki   # or http_api
bash cursor_gen/hermes_app_bootstrap/scripts/00_preflight.sh
bash cursor_gen/hermes_app_bootstrap/scripts/01_clone_repos.sh
bash cursor_gen/hermes_app_bootstrap/scripts/02_install_hermes.sh
bash cursor_gen/hermes_app_bootstrap/scripts/03_create_profile.sh
bash cursor_gen/hermes_app_bootstrap/scripts/04_install_env.sh
bash cursor_gen/hermes_app_bootstrap/scripts/05_wire_backend.sh
bash cursor_gen/hermes_app_bootstrap/scripts/06_channel_cutover_check.sh
# HUMAN: pair channels if 06 says so
bash cursor_gen/hermes_app_bootstrap/scripts/07_smoke.sh
```

Local Mac first. AWS only after the Mac smoke is green **or** the human says the laptop gateway is stopped.

---

<h2 id="human-gates" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">6. Human gates</h2>

Stop and ask the human when:

| Gate | Why |
|------|-----|
| `HG-TOKEN` | Telegram bot token / model API key must be pasted into the profile `.env` |
| `HG-CUTOVER` | Old gateway still owns the same bots |
| `HG-WA-QR` | WhatsApp `hermes -p <profile> whatsapp` needs a phone scan |
| `HG-WIKI-UI` | LLM Wiki desktop must be opened once so API + token exist (Mac) |
| `HG-AWS-WIKI` | AWS has no LLM Wiki desktop; human must choose tunnel vs HTTP backend |

---

<h2 id="done-checks" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">7. Done checks</h2>

- `hermes -p "$HERMES_PROFILE" config check` exits 0
- Profile `config.yaml` parses; MCP `@` args are quoted
- Backend health: wiki ` /api/v1/health` **or** `BACKEND_HEALTH_URL`
- After cutover: `hermes -p "$HERMES_PROFILE" gateway status` shows supervised/running
- Human sends one Telegram **or** WhatsApp message and gets a reply
- No secret values appear in the agent’s report
