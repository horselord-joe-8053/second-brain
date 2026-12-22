"""Idempotent local venv + Docling CLI for pdf_proc/docling."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def docling_root() -> Path:
    """Return pdf_proc/docling (parent of scripts/)."""
    return Path(__file__).resolve().parent.parent


def project_root(doc_root: Path | None = None) -> Path:
    """Find second_brain repo root by walking up from doc_root."""
    start = (doc_root or docling_root()).resolve()
    for candidate in (start, *start.parents):
        if (candidate / ".git").is_dir() or (candidate / "AGENTS.md").is_file():
            return candidate
    raise RuntimeError(f"could not locate project root above {start}")


def ensure_venv(doc_root: Path | None = None) -> Path:
    """Create .venv if missing and pip-install requirements.txt (no-op when satisfied)."""
    root = doc_root or docling_root()
    venv = root / ".venv"
    py = venv / "bin" / "python"
    req = root / "requirements.txt"
    if not req.is_file():
        raise FileNotFoundError(f"missing {req}")
    if not venv.is_dir():
        print(f"docling env: creating {venv}", file=sys.stderr)
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    cli = venv / "bin" / "docling"
    if cli.is_file():
        return cli
    print(
        "docling env: installing requirements (first run may compile docling-parse; "
        "often 15–40 minutes on macOS).",
        file=sys.stderr,
    )
    env = os.environ.copy()
    # Homebrew lcms2 headers use `register`; docling-parse builds as C++17.
    if sys.platform == "darwin":
        flag = "-Wno-register"
        env["CXXFLAGS"] = f"{env.get('CXXFLAGS', '').strip()} {flag}".strip()
        env["CFLAGS"] = f"{env.get('CFLAGS', '').strip()} {flag}".strip()
    subprocess.run([str(py), "-m", "pip", "install", "-U", "pip"], check=True, env=env)
    subprocess.run([str(py), "-m", "pip", "install", "-r", str(req)], check=True, env=env)
    if not cli.is_file():
        raise RuntimeError(f"docling CLI not found after install: {cli}")
    return cli


def ensure_docker() -> None:
    """Verify Docker daemon is reachable before containerized conversion."""
    subprocess.run(["docker", "info"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_docling_convert(
    cli: Path,
    *,
    pdf: Path,
    dest_dir: Path,
    output_file: Path,
    target_format: str,
    ocr_enabled: bool,
    image_mode: str | None,
    doc_root: Path | None = None,
) -> None:
    """Invoke `docling convert` once for a single PDF with a fixed output path."""
    root = (doc_root or docling_root()).resolve()
    pdf = pdf.resolve()
    dest_dir = dest_dir.resolve()
    output_file = output_file.resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    num_threads = os.environ.get("DOCLING_NUM_THREADS", "4")
    if os.environ.get("DOCLING_USE_DOCKER") == "1":
        _run_docling_convert_docker(
            root,
            pdf=pdf,
            dest_dir=dest_dir,
            output_file=output_file,
            target_format=target_format,
            ocr_enabled=ocr_enabled,
            image_mode=image_mode,
            num_threads=num_threads,
        )
        return
    cmd: list[str] = [
        str(cli),
        "convert",
        str(pdf),
        "--from",
        "pdf",
        "--to",
        target_format,
        "--device",
        os.environ.get("DOCLING_DEVICE", "cpu"),
        "--num-threads",
        num_threads,
        "--output",
        str(dest_dir),
        "--output-file",
        str(output_file),
    ]
    if not ocr_enabled:
        cmd.append("--no-ocr")
    if image_mode and target_format in ("md", "html"):
        cmd.extend(["--image-export-mode", image_mode])
    env = os.environ.copy()
    env.setdefault("OMP_NUM_THREADS", num_threads)
    subprocess.run(cmd, check=True, env=env)


def _run_docling_convert_docker(
    doc_root: Path,
    *,
    pdf: Path,
    dest_dir: Path,
    output_file: Path,
    target_format: str,
    ocr_enabled: bool,
    image_mode: str | None,
    num_threads: str,
) -> None:
    """Run Docling CLI inside the official docling-serve Linux image (default PDF pipeline)."""
    image = os.environ.get(
        "DOCLING_DOCKER_IMAGE",
        "quay.io/docling-project/docling-serve:latest",
    )
    in_pdf = pdf.relative_to(doc_root)
    out_dir = dest_dir.relative_to(doc_root)
    out_file = output_file.relative_to(doc_root)
    device = os.environ.get("DOCLING_DEVICE", "cpu")
    cmd: list[str] = [
        "docker",
        "run",
        "--rm",
        "--entrypoint",
        "docling",
        "-v",
        f"{doc_root}:/work",
        "-e",
        "HF_HOME=/work/.cache/huggingface-docker",
        "-e",
        f"DOCLING_DEVICE={device}",
        "-e",
        f"DOCLING_NUM_THREADS={num_threads}",
        image,
        "convert",
        f"/work/{in_pdf.as_posix()}",
        "--from",
        "pdf",
        "--to",
        target_format,
        "--device",
        device,
        "--num-threads",
        num_threads,
        "--output",
        f"/work/{out_dir.as_posix()}",
        "--output-file",
        f"/work/{out_file.as_posix()}",
    ]
    if not ocr_enabled:
        cmd.append("--no-ocr")
    if image_mode and target_format in ("md", "html"):
        cmd.extend(["--image-export-mode", image_mode])
    subprocess.run(cmd, check=True)
