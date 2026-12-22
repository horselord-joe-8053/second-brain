#!/usr/bin/env bash
# Check host tools needed before Hermes bootstrap.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

info "kit=$(kit_root)"
info "repo=$(repo_root)"
info "profile=$(hermes_profile_name)"
info "backend=$(backend_kind)"
info "uname=$(uname -s) $(uname -m)"

need_cmd git
need_cmd curl
need_cmd python3

if command -v node >/dev/null 2>&1; then
  info "node=$(node -v)"
else
  info "node missing — required later for WhatsApp bridge and llm_wiki MCP"
fi

ensure_hermes_path
if command -v hermes >/dev/null 2>&1; then
  info "hermes=$(command -v hermes)"
else
  info "hermes not on PATH yet (02_install_hermes.sh will install)"
fi

info "preflight OK"
