#!/usr/bin/env bash
# Run batch conversion via official Linux Docling image (Docker Desktop).
# Same flags as convert.sh; skips local .venv / macOS native stack.
set -euo pipefail

DOC_ROOT="$(cd "$(dirname "$0")" && pwd)"
export DOCLING_USE_DOCKER=1
exec python3.12 "$DOC_ROOT/scripts/convert_input_dir.py" "$@"
