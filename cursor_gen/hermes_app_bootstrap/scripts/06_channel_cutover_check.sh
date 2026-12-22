#!/usr/bin/env bash
# Refuse to attach the same Telegram token while another local env still holds it
# and the human has not approved cutover. Does not print token values.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

HOME_DIR="$(profile_home)"
PROFILE_ENV="$HOME_DIR/.env"
DEFAULT_ENV="${HOME}/.hermes/.env"

[[ -f "$PROFILE_ENV" ]] || die "missing $PROFILE_ENV — run 04_install_env.sh"

has_tg=0
has_wa=0
env_key_set "$PROFILE_ENV" TELEGRAM_BOT_TOKEN && env_key_set "$PROFILE_ENV" TELEGRAM_ALLOWED_USERS && has_tg=1
if env_key_set "$PROFILE_ENV" WHATSAPP_ALLOWED_USERS; then
  if grep -Eq '^WHATSAPP_ENABLED=(1|true|yes|TRUE|YES)$' "$PROFILE_ENV"; then
    has_wa=1
  fi
fi

if [[ "$has_tg" -eq 0 && "$has_wa" -eq 0 ]]; then
  gate "HG-TOKEN: add Telegram and/or WhatsApp keys to $PROFILE_ENV after the human approves cutover"
fi

# Compare tokens without printing them.
if [[ "$has_tg" -eq 1 && -f "$DEFAULT_ENV" ]] && env_key_set "$DEFAULT_ENV" TELEGRAM_BOT_TOKEN; then
  default_tok="$(grep -E '^TELEGRAM_BOT_TOKEN=' "$DEFAULT_ENV" | tail -1 | cut -d= -f2-)"
  profile_tok="$(grep -E '^TELEGRAM_BOT_TOKEN=' "$PROFILE_ENV" | tail -1 | cut -d= -f2-)"
  if [[ -n "$default_tok" && "$default_tok" == "$profile_tok" ]]; then
    if [[ "${CUTOVER_OK:-}" != "1" ]]; then
      gate "HG-CUTOVER: default ~/.hermes/.env still has the same TELEGRAM_BOT_TOKEN. Stop the old gateway, then re-run with CUTOVER_OK=1"
    fi
    ensure_hermes_path
    if command -v hermes >/dev/null 2>&1; then
      if hermes gateway status 2>/dev/null | grep -qE 'Gateway is supervised|Gateway is running'; then
        # default gateway still up — only safe if human stopped it; status may still show the service
        info "default gateway status still reports running; confirm it is not polling Telegram"
      fi
    fi
    info "cutover flag set; same Telegram token is allowed only because the old owner must be stopped"
  fi
fi

if [[ "$has_wa" -eq 1 ]]; then
  info "WhatsApp enabled on profile — human must re-pair with: hermes -p $(hermes_profile_name) whatsapp"
fi

info "channel check OK (secrets not printed)"
