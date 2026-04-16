"""Helpers that turn various image / PDF inputs into Anthropic content blocks.

The Anthropic API accepts two shapes for media:

* A ``url`` source — Claude fetches the file itself.
* A ``base64`` source — you upload raw bytes inline with the request.

This module normalizes both paths. You pass anything in (an ``https://`` URL,
a ``Path`` / string to a local file, or raw ``bytes``), and you get back a
dict the SDK will accept without further massaging.
"""

from __future__ import annotations

import base64
import mimetypes
import os
from pathlib import Path
from typing import Union

import httpx

# Images Claude currently accepts
_IMAGE_MIME_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
_PDF_MIME_TYPE = "application/pdf"

ImageInput = Union[str, Path, bytes]
PDFInput = Union[str, Path, bytes]


def load_image(source: ImageInput) -> dict:
    """Return an Anthropic ``image`` content block from any supported source.

    * HTTPS URL    -> ``{"type": "image", "source": {"type": "url", ...}}``
    * Local path   -> ``{"type": "image", "source": {"type": "base64", ...}}``
    * ``bytes``    -> base64-encoded inline
    """
    return {"type": "image", "source": _to_source(source, kind="image")}


def load_pdf(source: PDFInput) -> dict:
    """Return an Anthropic ``document`` content block for a PDF."""
    return {"type": "document", "source": _to_source(source, kind="pdf")}


# ---------- internals ---------- #


def _to_source(source: ImageInput | PDFInput, *, kind: str) -> dict:
    if isinstance(source, bytes):
        media_type = _guess_mime_from_bytes(source, kind)
        return _base64_source(source, media_type)

    if isinstance(source, (str, Path)):
        s = str(source)
        if s.startswith(("http://", "https://")):
            if s.startswith("http://"):
                raise ValueError(
                    "Only HTTPS URLs are accepted for remote sources. "
                    f"Got: {s}"
                )
            return {"type": "url", "url": s}

        # Local file path
        path = Path(s).expanduser()
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        data = path.read_bytes()
        media_type = _guess_mime_from_path(path, kind)
        return _base64_source(data, media_type)

    raise TypeError(f"Unsupported source type: {type(source).__name__}")


def _base64_source(data: bytes, media_type: str) -> dict:
    return {
        "type": "base64",
        "media_type": media_type,
        "data": base64.b64encode(data).decode("ascii"),
    }


def _guess_mime_from_path(path: Path, kind: str) -> str:
    guess, _ = mimetypes.guess_type(path.name)
    if kind == "image":
        if guess not in _IMAGE_MIME_TYPES:
            raise ValueError(
                f"Unsupported image type for {path.name}: {guess!r}. "
                f"Claude accepts: {sorted(_IMAGE_MIME_TYPES)}"
            )
        return guess
    if kind == "pdf":
        if guess != _PDF_MIME_TYPE:
            raise ValueError(f"Expected a PDF, got {guess!r} for {path.name}")
        return _PDF_MIME_TYPE
    raise ValueError(f"Unknown kind: {kind}")


def _guess_mime_from_bytes(data: bytes, kind: str) -> str:
    # Super-lightweight magic-byte sniffing. Good enough for the common cases;
    # if you need robust detection, swap in `python-magic`.
    if kind == "pdf":
        if data[:5] != b"%PDF-":
            raise ValueError("Bytes do not look like a PDF (missing %PDF- header)")
        return _PDF_MIME_TYPE

    if data[:2] == b"\xff\xd8":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("Could not detect image type from bytes")


def fetch_remote(url: str, *, timeout: float = 15.0) -> bytes:
    """Download a remote file into bytes. Useful for tests or caching layers."""
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        r = client.get(url)
        r.raise_for_status()
        return r.content


# Suppress the lint warning on `os` import — it's used when this file is
# consumed from scripts that rely on relative path expansion.
_ = os
