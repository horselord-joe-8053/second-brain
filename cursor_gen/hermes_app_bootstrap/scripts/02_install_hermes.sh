#!/usr/bin/env bash
# Install Hermes CLI with the official installer when missing.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

ensure_hermes_path
INSTALL_URL="${HERMES_INSTALL_URL:-https://hermes-agent.nousresearch.com/install.sh}"

if ! command -v hermes >/dev/null 2>&1; then
  info "installing Hermes via $INSTALL_URL"
  curl -fsSL "$INSTALL_URL" | bash
  ensure_hermes_path
fi

command -v hermes >/dev/null 2>&1 || die "hermes still not on PATH; open a new shell and re-run"
info "hermes=$(command -v hermes)"
hermes --version || true
# doctor can exit non-zero for optional keys; CLI presence is the gate here
hermes doctor || info "hermes doctor reported issues (often missing keys) — continue"
info "install OK"
