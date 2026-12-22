#!/usr/bin/env bash
# Attach the chosen backend to the Hermes profile (MCP or HTTP skill).
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

HOME_DIR="$(profile_home)"
KIND="$(backend_kind)"
[[ -d "$HOME_DIR" ]] || die "run 03_create_profile.sh first"

if [[ "$KIND" == "second_brain_wiki" ]]; then
  LW="$(find_llm_wiki_root)"
  MCP_JS="$LW/mcp-server/dist/src/index.js"
  BRAIN_PROFILE="${BRAIN_PROFILE:-retail}"
  BRAIN_ROOT="$(repo_root)/brain/${BRAIN_PROFILE}"
  [[ -f "$MCP_JS" ]] || die "missing $MCP_JS — run 01_clone_repos.sh"
  [[ -d "$BRAIN_ROOT" ]] || die "missing brain root $BRAIN_ROOT"
  export HERMES_CONFIG="$HOME_DIR/config.yaml"
  export MCP_JS BRAIN_ROOT
  python3 "$(dirname "$0")/merge_profile_mcp.py"
  info "wired second_brain_wiki MCP into $HERMES_CONFIG"
elif [[ "$KIND" == "http_api" ]]; then
  SKILL_DIR="$HOME_DIR/skills/http-backend"
  mkdir -p "$SKILL_DIR"
  cat >"$SKILL_DIR/SKILL.md" <<'EOF'
---
name: http-backend
description: Call the project HTTP API named by BACKEND_BASE_URL. Use for health checks and documented endpoints. Do not invent response data.
---

# http-backend

1. Read `BACKEND_BASE_URL` and optional `BACKEND_API_TOKEN` from the environment.
2. `GET ${BACKEND_HEALTH_URL:-$BACKEND_BASE_URL/health}` before other calls.
3. Call only endpoints the human documented for this project.
4. If `BACKEND_API_TOKEN` is set, send `Authorization: Bearer` and never print the token.
5. Cite response fields. If the API fails, say so.
EOF
  info "installed HTTP skill at $SKILL_DIR/SKILL.md"
else
  die "unknown BACKEND_KIND=$KIND (use second_brain_wiki or http_api)"
fi

info "wire OK"
