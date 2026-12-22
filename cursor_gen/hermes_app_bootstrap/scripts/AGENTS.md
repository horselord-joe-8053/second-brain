# AGENTS.md — scripts

Run from the Second Brain repo root unless noted. All scripts are idempotent and must not print secrets.

## Document outline

1. [Env](#env) — variables.
2. [Order](#order) — 00 to 07.
3. [Exit codes](#exit) — when to stop.

---

<h2 id="env" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Env</h2>

| Variable | Default | Meaning |
|----------|---------|---------|
| `HERMES_PROFILE` | `appbot` | New profile name |
| `BACKEND_KIND` | `second_brain_wiki` | `second_brain_wiki` or `http_api` |
| `SECOND_BRAIN_ROOT` | repo root | Clone path |
| `LLM_WIKI_ROOT` | sibling `nu_llm_wiki` or `llm-wiki` | Wiki repo |
| `BRAIN_PROFILE` | `retail` | Folder under `brain/` |
| `CUTOVER_OK` | unset | Set `1` only after the human approves channel cutover |

---

<h2 id="order" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Order</h2>

| Script | Does |
|--------|------|
| `00_preflight.sh` | OS, git, curl, python3 |
| `01_clone_repos.sh` | Clone missing GitHub repos |
| `02_install_hermes.sh` | Official Hermes CLI install |
| `03_create_profile.sh` | `hermes profile create` without channels |
| `04_install_env.sh` | Copy `templates/env.example` if needed |
| `05_wire_backend.sh` | MCP or HTTP skill |
| `06_channel_cutover_check.sh` | Refuse dual ownership |
| `07_smoke.sh` | Config parse, backend health, no secrets |

---

<h2 id="exit" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Exit codes</h2>

- `0` — step ok
- `2` — human gate (token, QR, cutover, wiki UI)
- `1` — hard failure

On exit `2`, stop and ask the human. Do not invent tokens.
