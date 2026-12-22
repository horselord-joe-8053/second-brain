# Backend: Second Brain wiki

## Document outline

1. [Pieces](#pieces) — repos and processes.
2. [Mac](#mac) — local desktop API.
3. [Remote Hermes](#remote) — tunnel or LAN.
4. [Smoke](#smoke) — health + search.

---

<h2 id="pieces" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Pieces</h2>

| Piece | Location |
|-------|----------|
| Corpus + skills + merge scripts | `second-brain` GitHub repo |
| Wiki app + MCP server | `llm-wiki` GitHub repo |
| MCP entry | `$LLM_WIKI_ROOT/mcp-server/dist/src/index.js` |
| HTTP API | `http://127.0.0.1:19828/api/v1` |
| Brain files | `$SECOND_BRAIN_ROOT/brain/<profile>` |

Build MCP if `dist/` is missing:

```bash
cd "$LLM_WIKI_ROOT/mcp-server" && npm install && npm run build
```

---

<h2 id="mac" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Mac</h2>

```bash
cd "$SECOND_BRAIN_ROOT"
./scripts/brain/llm-wiki.sh start
./scripts/brain/llm-wiki.sh status   # expect: up
```

If status says the API token is missing, stop (`HG-WIKI-UI`): the human opens LLM Wiki → Settings → API + MCP → save once. Do not generate a new token unless asked.

---

<h2 id="remote" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Remote Hermes</h2>

LLM Wiki desktop is a Mac app. A remote Hermes may still use `llm_wiki` MCP when:

1. The Mac wiki API is reachable (SSH reverse/local tunnel, or LAN with token auth), and
2. The remote profile sets `LLM_WIKI_API_BASE_URL` to that reachable URL.

Otherwise use `BACKEND_KIND=http_api` and the other project’s API. Do not pretend the AWS box can launch the Mac `.app`.

---

<h2 id="smoke" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Smoke</h2>

```bash
curl -fsS "$LLM_WIKI_API_BASE_URL/health"
# authenticated search uses the token; scripts must not echo it
```

Then `hermes -p "$HERMES_PROFILE" mcp test llm_wiki` when the CLI lists that server.
