# AGENTS.md — backends

How the new Hermes profile reaches a project.

## Document outline

1. [Pick a kind](#pick) — wiki MCP or HTTP.
2. [second_brain_wiki](#wiki) — current product path.
3. [http_api](#http) — generic project.
4. [Wire](#wire) — script 05.

---

<h2 id="pick" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Pick a kind</h2>

Set `BACKEND_KIND`:

| Value | Use when |
|-------|----------|
| `second_brain_wiki` | The agent should query this repo’s LLM Wiki + brain files |
| `http_api` | The other project already exposes HTTP endpoints |

MCP is how Hermes prefers to call tools. HTTP is fine as the **backend**. Either wrap HTTP in MCP, or install the skill in [`http-api.md`](./http-api.md) so the agent `curl`s the API.

---

<h2 id="wiki" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. second_brain_wiki</h2>

Needs:

- Clone `llm-wiki` next to `second-brain` (folder name may be `nu_llm_wiki` or `llm-wiki`)
- Built MCP: `mcp-server/dist/src/index.js`
- Wiki API up, token in the profile env
- `BRAIN_ROOT` absolute path to the brain profile dir

Read [`second-brain.md`](./second-brain.md). On AWS, also read [`../aws/AGENTS.md`](../aws/AGENTS.md) — the desktop wiki is Mac-only.

---

<h2 id="http" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. http_api</h2>

Needs:

- `BACKEND_BASE_URL` (example `https://api.examplecorp.com`)
- `BACKEND_HEALTH_URL` (defaults to `$BACKEND_BASE_URL/health`)
- Optional `BACKEND_API_TOKEN`

No LLM Wiki clone. Script 05 writes a skill that calls the health URL and documents the base URL for the agent.

---

<h2 id="wire" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Wire</h2>

```bash
bash cursor_gen/hermes_app_bootstrap/scripts/05_wire_backend.sh
```

That script writes the profile `mcp_servers:` block (wiki kind) or installs the HTTP skill (http kind). Quote every MCP arg that starts with `@`.
