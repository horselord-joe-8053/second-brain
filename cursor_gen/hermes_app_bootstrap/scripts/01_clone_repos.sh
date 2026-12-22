#!/usr/bin/env bash
# Clone second-brain and, for the wiki backend, llm-wiki. Does not pull secrets.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

SB_URL="${SECOND_BRAIN_GIT_URL:-https://github.com/horselord-joe-8053/second-brain.git}"
LW_URL="${LLM_WIKI_GIT_URL:-https://github.com/horselord-joe-8053/llm-wiki.git}"
SB="$(repo_root)"
PARENT="$(cd "$SB/.." && pwd)"

if [[ ! -d "$SB/.git" ]]; then
  info "cloning second-brain into $SB"
  git clone "$SB_URL" "$SB"
else
  info "second-brain already present at $SB"
fi

if [[ "$(backend_kind)" == "second_brain_wiki" ]]; then
  LW="$(find_llm_wiki_root)"
  if [[ ! -d "$LW/.git" ]]; then
    info "cloning llm-wiki into $LW"
    git clone "$LW_URL" "$LW"
  else
    info "llm-wiki already present at $LW"
  fi
  MCP_JS="$LW/mcp-server/dist/src/index.js"
  if [[ ! -f "$MCP_JS" ]]; then
    info "MCP dist missing — building"
    need_cmd npm
    (cd "$LW/mcp-server" && npm install && npm run build)
  fi
  [[ -f "$MCP_JS" ]] || die "MCP entry still missing: $MCP_JS"
else
  info "backend $(backend_kind): skip llm-wiki clone"
fi

info "clone OK"
