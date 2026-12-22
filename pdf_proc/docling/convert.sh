#!/usr/bin/env bash
# pdf_proc/docling — single entrypoint for batch PDF conversion via Docling.
#
# Wraps: scripts/convert_input_dir.py (creates .venv, pip install, encoded outputs).
#
# Usage (from anywhere):
#   /path/to/second_brain/pdf_proc/docling/convert.sh --src REL_DIR --target-format FORMAT [options]
#
#   Or from repo root:
#   ./pdf_proc/docling/convert.sh --src pdf_proc/docling/input_pdf/fridge-docs --target-format md
#
# Required:
#   --src PATH              Directory of PDFs, relative to second_brain repo root.
#                           Example: pdf_proc/docling/input_pdf/fridge-docs
#
#   --target-format FMT     Output type: md | html | txt
#                           Writes under pdf_proc/docling/output/{md|html|txt}/ mirroring --src layout.
#
# Optional:
#   --ocr                   Enable OCR (output tag: Ocr). Default: NonOcr (--no-ocr).
#   --image-export-mode M   For md/html only: placeholder | embedded | referenced (default: referenced).
#                           Maps to filename tags NoImage | ImageEmbedded | ImgReferenced.
#                           Ignored for txt (always NoImage in the name).
#   --force                 Reconvert even when the encoded output is newer than the PDF.
#   --project-root PATH     Override auto-detected repo root (default: parent of pdf_proc/docling).
#
# Output filenames (see INSTRUCTION_PROCESS_PDF_INPUT_DIR.md):
#   <pdf_stem>_<Ocr|NonOcr>_<NoImage|ImageEmbedded|ImgReferenced>.<ext>
#
# Examples:
#   ./pdf_proc/docling/convert.sh \
#     --src pdf_proc/docling/input_pdf/fridge-docs --target-format md
#
#   ./pdf_proc/docling/convert.sh \
#     --src pdf_proc/docling/input_pdf/fridge-docs --target-format md \
#     --image-export-mode embedded
#
#   ./pdf_proc/docling/convert.sh \
#     --src pdf_proc/docling/input_pdf/fridge-docs --target-format html \
#     --image-export-mode referenced
#
#   ./pdf_proc/docling/convert.sh \
#     --src pdf_proc/docling/input_pdf/fridge-docs --target-format txt --ocr
#
#   ./pdf_proc/docling/convert.sh --help
#
# Exit codes: 0 success; 1 conversion failures or Python error; 2 usage error (this script).
set -euo pipefail

DOC_ROOT="$(cd "$(dirname "$0")" && pwd)"
CONVERT_PY="$DOC_ROOT/scripts/convert_input_dir.py"

usage() {
  sed -n '/^# Usage (/,$ p' "$0" | tail -n +2 | sed '/^set -euo pipefail$/q' | sed '/^set -euo pipefail$/d' | sed 's/^# \?//'
}

if [[ ! -f "$CONVERT_PY" ]]; then
  echo "convert.sh: missing $CONVERT_PY" >&2
  exit 2
fi

if [[ $# -eq 0 ]] || [[ "${1:-}" == "-h" ]] || [[ "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

if ! command -v python3.12 >/dev/null 2>&1; then
  echo "convert.sh: python3.12 not found on PATH" >&2
  exit 2
fi

exec python3.12 "$CONVERT_PY" "$@"
