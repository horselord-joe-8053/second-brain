#!/usr/bin/env python3.12
"""Batch-convert PDFs under a repo-relative directory with Docling and encoded output names."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _docling_env import (  # noqa: E402
    docling_root,
    ensure_docker,
    ensure_venv,
    project_root,
    run_docling_convert,
)
from _naming import ConversionProfile, encoded_basename, output_extension  # noqa: E402

_FORMAT_ALIASES = {"txt": "text", "text": "text", "md": "md", "html": "html"}
_IMAGE_CHOICES = ("placeholder", "embedded", "referenced")


def _normalize_format(raw: str) -> str:
    """Map CLI target format to Docling --to value."""
    key = raw.lstrip(".").lower()
    if key not in _FORMAT_ALIASES:
        raise argparse.ArgumentTypeError(f"unsupported format {raw!r}; use md, html, or txt")
    return _FORMAT_ALIASES[key]


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Build argparse namespace for convert_input_dir."""
    ap = argparse.ArgumentParser(
        description="Convert all PDFs under --src using Docling; names encode OCR and image mode.",
    )
    ap.add_argument(
        "--src",
        required=True,
        help="Source directory of PDFs, relative to repo root (e.g. pdf_proc/docling/input_pdf/fridge-docs)",
    )
    ap.add_argument(
        "--target-format",
        required=True,
        type=_normalize_format,
        help="Output type: md, html, or txt",
    )
    ap.add_argument(
        "--ocr",
        action="store_true",
        help="Enable OCR (default: NonOcr / --no-ocr)",
    )
    ap.add_argument(
        "--image-export-mode",
        choices=_IMAGE_CHOICES,
        default="referenced",
        help="For md/html only; ignored for txt (filename uses NoImage)",
    )
    ap.add_argument(
        "--force",
        action="store_true",
        help="Reconvert even when output is newer than the PDF",
    )
    ap.add_argument(
        "--project-root",
        type=Path,
        default=None,
        help="Override repo root (default: auto-detect above pdf_proc/docling)",
    )
    return ap.parse_args(argv)


def _collect_pdfs(src_dir: Path) -> list[Path]:
    """Sorted list of PDF paths under src_dir."""
    if not src_dir.is_dir():
        raise FileNotFoundError(f"--src is not a directory: {src_dir}")
    pdfs = sorted(src_dir.rglob("*.pdf"))
    if not pdfs:
        raise FileNotFoundError(f"no PDFs under {src_dir}")
    return pdfs


def _should_skip(pdf: Path, output_file: Path, force: bool) -> bool:
    """True when an existing output is at least as new as the source PDF."""
    if force or not output_file.is_file():
        return False
    return output_file.stat().st_mtime >= pdf.stat().st_mtime


def main(argv: list[str] | None = None) -> int:
    """Ensure venv, then convert each PDF with a deterministic encoded output name."""
    args = _parse_args(argv)
    doc_root = docling_root()
    repo = args.project_root or project_root(doc_root)
    src_dir = (repo / args.src).resolve()
    pdfs = _collect_pdfs(src_dir)

    out_format_dir = {"md": "md", "html": "html", "text": "txt"}[args.target_format]
    out_root = doc_root / "output" / out_format_dir

    image_mode = None if args.target_format == "text" else args.image_export_mode
    profile = ConversionProfile(
        ocr_enabled=args.ocr,
        image_mode=image_mode,
        target_format=args.target_format,  # type: ignore[arg-type]
    )

    cache = doc_root / ".cache" / "huggingface"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("HF_HOME", str(cache))

    use_docker = os.environ.get("DOCLING_USE_DOCKER") == "1"
    if use_docker:
        ensure_docker()
        cli = doc_root / ".venv" / "bin" / "docling"
    else:
        cli = ensure_venv(doc_root)
    converted = skipped = failed = 0

    for pdf in pdfs:
        rel_parent = pdf.parent.relative_to(src_dir)
        stem = pdf.stem
        base = encoded_basename(stem, profile)
        ext = output_extension(args.target_format)  # type: ignore[arg-type]
        dest_dir = out_root / rel_parent
        output_file = dest_dir / f"{base}{ext}"

        if _should_skip(pdf, output_file, args.force):
            print(f"skip (up-to-date): {output_file.relative_to(doc_root)}")
            skipped += 1
            continue

        rel_pdf = pdf.relative_to(repo)
        print(f"convert: {rel_pdf} -> {output_file.relative_to(doc_root)}")
        try:
            run_docling_convert(
                cli,
                pdf=pdf,
                dest_dir=dest_dir,
                output_file=output_file,
                target_format=args.target_format,
                ocr_enabled=args.ocr,
                image_mode=image_mode,
                doc_root=doc_root,
            )
            converted += 1
        except subprocess.CalledProcessError as exc:
            print(f"FAILED: {rel_pdf} (exit {exc.returncode})", file=sys.stderr)
            failed += 1

    print(
        f"done: converted={converted} skipped={skipped} failed={failed} "
        f"output={out_root.relative_to(doc_root)}",
        file=sys.stderr,
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
