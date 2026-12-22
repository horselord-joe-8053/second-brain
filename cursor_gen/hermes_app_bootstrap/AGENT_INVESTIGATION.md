# Investigation — Hermes × Second Brain (2026-12-22)

Facts checked against this laptop’s repo, sibling `nu_llm_wiki`, and live Hermes docs. No secret values are recorded here.

## Document outline

1. [Answer in one paragraph](#answer) — MCP vs folders.
2. [Live path](#live-path) — message to wiki answer.
3. [MCP catalog](#mcp) — three servers.
4. [HTTP under MCP](#http) — port 19828.
5. [Channels](#channels) — Telegram + WhatsApp ownership.
6. [Second agent implications](#second) — Mac then AWS.
7. [Sources](#sources) — files read.

---

<h2 id="answer" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Answer in one paragraph</h2>

Hermes works with this Second Brain **through MCP**. The main knowledge tool is the **LLM Wiki MCP server**, a Node stdio process that calls the LLM Wiki **HTTP API**. A second MCP server exposes the **brain profile directory** for fallback file reads. Hermes skills (`query-brain`) tell the model to search the compiled wiki first, then escalate to raw extracts. Walking `brain/` as unstructured source is the fallback, not the primary path.

---

<h2 id="live-path" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Live path</h2>

```mermaid
graph LR
  U[Telegram or WhatsApp] --> G[Hermes gateway]
  G --> H[Hermes agent]
  H --> M1[MCP llm_wiki]
  H --> M2[MCP second_brain_fs]
  M1 --> API[LLM Wiki HTTP :19828]
  API --> W[brain profile wiki]
  M2 --> FS[brain profile files]

  style U fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style G fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style H fill:#ede7f6,stroke:#5e35b1,stroke-width:1px,font-size:9px
  style M1 fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style M2 fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style API fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style W fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style FS fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
```

Operator start on this Mac today:

```bash
./scripts/brain/llm-wiki.sh start
./scripts/brain/agent.sh start
```

`agent.sh start` runs `apply-stack-config.sh`, which merges MCP + platforms into `~/.hermes/config.yaml`.

---

<h2 id="mcp" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. MCP catalog</h2>

Canonical file: `config/second-brain.mcp-servers.yaml`.

| Server | Command | Role |
|--------|---------|------|
| `llm_wiki` | `node …/mcp-server/dist/src/index.js` | Wiki status, set project, search, read, graph, chat |
| `second_brain_fs` | `npx @modelcontextprotocol/server-filesystem <brain_root>` | Read files under the active brain profile |
| `retail_pg` | `npx @modelcontextprotocol/server-postgres …` | Dev Postgres smoke; production retail path is a sidecar |

`@` package names **must be quoted** in `~/.hermes/config.yaml`. Unquoted `@modelcontextprotocol/...` makes Hermes stay on last-good settings.

Skills live in `harness/second-brain/skills/` and are attached via `skills.external_dirs`. Bundled Hermes skill `llm-wiki` stays **disabled** so it does not become a second compiler.

Default filesystem root after profile resolution: `brain/retail`. Live wiki **current project** on this laptop has been `brain/retail-md` during retail evals. Agents must call `llm_wiki_set_project` to the path the human names.

---

<h2 id="http" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. HTTP under MCP</h2>

From `nu_llm_wiki/mcp-server`:

- Default API: `http://127.0.0.1:19828` (`LLM_WIKI_API_BASE_URL` overrides)
- Auth: `LLM_WIKI_API_TOKEN`
- Health: `GET /api/v1/health`
- Search: `POST /api/v1/projects/current/search` (or project id)

The desktop app must be running with API + MCP enabled. Token lives in macOS app-state and is copied into `.env` by `scripts/brain/llm-wiki.sh`. LAN bind is optional (`allowLanAccess`); default is localhost only.

A remote Hermes can use the same MCP **if** it can reach that HTTP API (SSH tunnel or LAN) and has the token. AWS has no LLM Wiki desktop app in this kit.

---

<h2 id="channels" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. Channels</h2>

- Gateway is a launchd service on this Mac (`ai.hermes.gateway`).
- Telegram: bot token + allowed user ids in `~/.hermes/.env`.
- WhatsApp: Baileys bridge, `WHATSAPP_MODE=bot`, session under `~/.hermes/whatsapp/session`.
- Allowed users ≠ bot number. Allowed users are who may talk to the bot.
- Hermes profiles **do not clone channels** by default, because two pollers on one token fight.
- Host rule from Hermes docs: one gateway per host can multiplex profiles, but **a bot belongs to one profile**.

This laptop’s working restore path was: fix YAML → start wiki → re-pair WhatsApp (`hermes whatsapp`, Re-pair `Y`, scan QR on the **bot** phone) → `hermes gateway restart`.

---

<h2 id="second" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">6. Second agent implications</h2>

| Goal | Safe approach |
|------|----------------|
| Same Telegram + WhatsApp | Cut over. Stop old gateway first. Re-pair WhatsApp on the new host. |
| Same Mac, two agents at once | Second profile needs **different** bots, or the first agent must release the channels. |
| Different backend | New MCP and/or HTTP skill. Do not reuse wiki MCP unless the backend is LLM Wiki. |
| AWS headless | Hermes CLI + systemd. No LLM Wiki desktop. Tunnel to the Mac API or use the project HTTP API. |
| GitHub | Clone `second-brain`. Clone `llm-wiki` only for the wiki backend. Build MCP: `cd mcp-server && npm install && npm run build`. |

---

<h2 id="sources" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">7. Sources</h2>

- `config/second-brain.mcp-servers.yaml`
- `scripts/brain/adapters/hermes/merge-hermes-wiring.py`
- `scripts/brain/llm-wiki.sh`, `scripts/brain/agent.sh`
- `harness/second-brain/skills/query-brain/SKILL.md`
- `docs_manual_gen/MORE_SECOND_BRAIN_QUERY_HERMES_MCP.md`
- `docs_manual_gen/RUNBOOK_HARNESS_HERMES.md`
- `nu_llm_wiki/mcp-server/dist/src/api-client.js`
- Hermes docs: profiles, multi-profile gateways, WhatsApp, Telegram, install.sh
