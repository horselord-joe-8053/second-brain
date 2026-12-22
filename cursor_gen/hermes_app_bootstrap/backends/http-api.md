# Backend: generic HTTP API

Use this when the other project is **not** LLM Wiki.

## Document outline

1. [Contract](#contract) — env vars.
2. [Skill](#skill) — what the agent follows.
3. [Optional MCP](#mcp) — if the project later adds one.

---

<h2 id="contract" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Contract</h2>

| Variable | Required | Meaning |
|----------|----------|---------|
| `BACKEND_BASE_URL` | yes | API origin, no trailing slash |
| `BACKEND_HEALTH_URL` | no | Defaults to `$BACKEND_BASE_URL/health` |
| `BACKEND_API_TOKEN` | no | Sent as `Authorization: Bearer …` when set |

The project owner documents real paths (`/v1/search`, `/v1/chat`, …) in the skill body after smoke.

---

<h2 id="skill" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Skill</h2>

Script 05 writes `skills/http-backend/SKILL.md` under the Hermes profile. The agent:

1. `GET` the health URL.
2. Calls the project endpoints named by the human.
3. Cites response fields. Does not invent backend data.

---

<h2 id="mcp" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Optional MCP</h2>

If the other team ships an MCP server, add it under `mcp_servers:` in the **profile** `config.yaml` and restart the gateway. Prefer MCP when tool schemas matter. HTTP + skill is enough for a first cutover.
