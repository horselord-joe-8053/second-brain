#!/usr/bin/env bash
# Smoke: profile config parse, backend health, optional gateway status. No secrets.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

ensure_hermes_path
HOME_DIR="$(profile_home)"
NAME="$(hermes_profile_name)"
KIND="$(backend_kind)"
CFG="$HOME_DIR/config.yaml"
ENV_FILE="$HOME_DIR/.env"

[[ -f "$CFG" ]] || die "missing $CFG — run 05_wire_backend.sh"

python3 - "$CFG" <<'PY'
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8")
try:
    import yaml
except ImportError:
    # stdlib fallback: at least reject the known unquoted @ MCP bug
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if s.startswith("- @"):
            raise SystemExit(f"unquoted @ arg at line {i}")
    print("smoke: PyYAML missing; unquoted-@ scan passed")
    raise SystemExit(0)
yaml.safe_load(text)
print("smoke: config.yaml parses")
PY

if command -v hermes >/dev/null 2>&1; then
  hermes -p "$NAME" config check >/dev/null || info "hermes config check returned non-zero (inspect without dumping .env)"
fi

if [[ "$KIND" == "second_brain_wiki" ]]; then
  BASE="${LLM_WIKI_API_BASE_URL:-http://127.0.0.1:19828/api/v1}"
  BASE="${BASE%/}"
  if curl -fsS -m 3 -o /dev/null "${BASE}/health"; then
    info "wiki health OK"
  else
    gate "HG-WIKI-UI: wiki API is down at ${BASE}/health"
  fi
elif [[ "$KIND" == "http_api" ]]; then
  # shellcheck source=/dev/null
  set -a
  [[ -f "$ENV_FILE" ]] && source "$ENV_FILE"
  set +a
  HEALTH="${BACKEND_HEALTH_URL:-${BACKEND_BASE_URL%/}/health}"
  [[ -n "${BACKEND_BASE_URL:-}" ]] || die "BACKEND_BASE_URL missing"
  if curl -fsS -m 5 -o /dev/null "$HEALTH"; then
    info "http backend health OK"
  else
    die "http backend health failed: $HEALTH"
  fi
fi

if command -v hermes >/dev/null 2>&1; then
  hermes -p "$NAME" gateway status || info "gateway not running yet (start after channel pairing)"
fi

info "smoke OK"
info "next: human sends one Telegram or WhatsApp message to the bot"
