#!/usr/bin/env bash
# Install a blank profile .env from the template. Never overwrite an existing file.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

HOME_DIR="$(profile_home)"
ENV_FILE="$HOME_DIR/.env"
EXAMPLE="$(kit_root)/templates/env.example"

[[ -d "$HOME_DIR" ]] || die "run 03_create_profile.sh first"
mkdir -p "$HOME_DIR"

if [[ -f "$ENV_FILE" ]]; then
  info "profile .env already exists (not overwritten)"
else
  cp "$EXAMPLE" "$ENV_FILE"
  chmod 600 "$ENV_FILE"
  info "wrote blank $ENV_FILE from template"
fi

need_model=0
env_key_set "$ENV_FILE" GEMINI_API_KEY || env_key_set "$ENV_FILE" OPENAI_API_KEY || need_model=1
if [[ "$need_model" -eq 1 ]]; then
  gate "HG-TOKEN: fill GEMINI_API_KEY or OPENAI_API_KEY in $ENV_FILE"
fi

if [[ "$(backend_kind)" == "second_brain_wiki" ]]; then
  env_key_set "$ENV_FILE" LLM_WIKI_API_TOKEN || gate "HG-TOKEN: fill LLM_WIKI_API_TOKEN in $ENV_FILE (or run llm-wiki.sh status on the Mac wiki host)"
fi

if [[ "$(backend_kind)" == "http_api" ]]; then
  env_key_set "$ENV_FILE" BACKEND_BASE_URL || gate "HG-TOKEN: fill BACKEND_BASE_URL in $ENV_FILE"
fi

info "env OK"
