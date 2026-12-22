#!/usr/bin/env bash
# Create the target Hermes profile without cloning messaging channels.
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

ensure_hermes_path
need_cmd hermes
NAME="$(hermes_profile_name)"
HOME_DIR="$(profile_home)"

if [[ "$NAME" == "default" ]]; then
  die "refusing to bootstrap into profile 'default' (that is the live Second Brain agent). Set HERMES_PROFILE=appbot"
fi

if [[ -d "$HOME_DIR" && -f "$HOME_DIR/config.yaml" ]]; then
  info "profile $NAME already exists at $HOME_DIR"
else
  info "creating profile $NAME (channels are not cloned)"
  hermes profile create "$NAME" --description "App bot from hermes_app_bootstrap"
fi

[[ -d "$HOME_DIR" ]] || die "profile home missing after create: $HOME_DIR"
info "profile home=$HOME_DIR"
info "create OK"
