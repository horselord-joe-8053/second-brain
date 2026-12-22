"""Encode Docling run options into deterministic output basenames (CamelCase tags)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ImageExportMode = Literal["placeholder", "embedded", "referenced"]
TargetFormat = Literal["md", "html", "text"]


@dataclass(frozen=True)
class ConversionProfile:
    """One Docling invocation's options, reflected in the output filename."""

    ocr_enabled: bool
    image_mode: ImageExportMode | None  # None when format has no image export
    target_format: TargetFormat


def _ocr_tag(ocr_enabled: bool) -> str:
    """Return Ocr or NonOcr segment for encoded filenames."""
    return "Ocr" if ocr_enabled else "NonOcr"


def _image_tag(image_mode: ImageExportMode | None, target_format: TargetFormat) -> str:
    """Map Docling image-export-mode to NoImage / ImageEmbedded / ImgReferenced."""
    if target_format == "text":
        return "NoImage"
    mode = image_mode or "embedded"
    return {
        "placeholder": "NoImage",
        "embedded": "ImageEmbedded",
        "referenced": "ImgReferenced",
    }[mode]


def encoded_basename(pdf_stem: str, profile: ConversionProfile) -> str:
    """Build `<stem>_<Ocr|NonOcr>_<ImageTag>` without extension."""
    parts = [
        pdf_stem,
        _ocr_tag(profile.ocr_enabled),
        _image_tag(profile.image_mode, profile.target_format),
    ]
    return "_".join(parts)


def output_extension(target_format: TargetFormat) -> str:
    """File extension for the primary artifact (.txt for Docling text export)."""
    return {"md": ".md", "html": ".html", "text": ".txt"}[target_format]
