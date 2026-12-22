#!/usr/bin/env bash
# Shared helpers for hermes_app_bootstrap scripts. Never print secret values.

kit_root() {
  cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
}

repo_root() {
  if [[ -n "${SECOND_BRAIN_ROOT:-}" ]]; then
    cd "$SECOND_BRAIN_ROOT" && pwd
    return
  fi
  cd "$(kit_root)/../.." && pwd
}

hermes_profile_name() {
  echo "${HERMES_PROFILE:-appbot}"
}

# default profile lives in ~/.hermes; named profiles in ~/.hermes/profiles/<name>
profile_home() {
  local name
  name="$(hermes_profile_name)"
  if [[ "$name" == "default" ]]; then
    echo "${HERMES_HOME:-$HOME/.hermes}"
  else
    echo "${HERMES_HOME:-$HOME/.hermes}/profiles/${name}"
  fi
}

backend_kind() {
  echo "${BACKEND_KIND:-second_brain_wiki}"
}

info() { echo "bootstrap: $*"; }
die() { echo "bootstrap: $*" >&2; exit 1; }
gate() { echo "bootstrap: HUMAN GATE: $*" >&2; exit 2; }

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "missing command: $1"
}

ensure_hermes_path() {
  export PATH="${HOME}/.local/bin:${HOME}/.hermes/hermes-agent:${PATH}"
}

# True when key exists and is non-empty in a dotenv file. Prints nothing.
env_key_set() {
  local file="$1" key="$2"
  [[ -f "$file" ]] || return 1
  local line
  line="$(grep -E "^${key}=" "$file" | tail -1 || true)"
  [[ -n "$line" ]] || return 1
  local val="${line#*=}"
  val="${val%\"}"
  val="${val#\"}"
  val="${val%\'}"
  val="${val#\'}"
  [[ -n "$val" ]]
}

find_llm_wiki_root() {
  if [[ -n "${LLM_WIKI_ROOT:-}" && -d "$LLM_WIKI_ROOT" ]]; then
    cd "$LLM_WIKI_ROOT" && pwd
    return
  fi
  local parent
  parent="$(cd "$(repo_root)/.." && pwd)"
  if [[ -d "$parent/nu_llm_wiki" ]]; then
    echo "$parent/nu_llm_wiki"
  elif [[ -d "$parent/llm-wiki" ]]; then
    echo "$parent/llm-wiki"
  else
    echo "$parent/llm-wiki"
  fi
}
