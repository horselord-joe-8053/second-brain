# AGENTS.md — templates

Copy from these files. Never fill real tokens into git.

## Document outline

1. [Files](#files) — what each template is.
2. [Use](#use) — who copies them.

---

<h2 id="files" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Files</h2>

| File | Purpose |
|------|---------|
| [`env.example`](./env.example) | Profile `.env` keys, empty values |
| [`backend.second-brain.example.yaml`](./backend.second-brain.example.yaml) | Wiki backend contract |
| [`backend.http.example.yaml`](./backend.http.example.yaml) | Generic HTTP contract |
| [`mcp-servers.second-brain.example.yaml`](./mcp-servers.second-brain.example.yaml) | Quoted MCP shape |

---

<h2 id="use" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Use</h2>

`scripts/04_install_env.sh` copies `env.example` to the profile `.env` only when that file is missing. The human fills secrets on the host.
