"""Build the ``messages`` payload for a multimodal Claude call.

Anthropic's API wants content as a list of blocks, where each block is either
``{"type": "text", ...}`` or an image / document block produced by
``media.load_image`` / ``media.load_pdf``. This module hides the shape.
"""

from __future__ import annotations

from typing import Iterable

from .media import ImageInput, PDFInput, load_image, load_pdf


def build_user_message(
    prompt: str,
    *,
    images: Iterable[ImageInput] | None = None,
    pdfs: Iterable[PDFInput] | None = None,
) -> dict:
    """Build a single user message with mixed content.

    The convention is PDFs first, then images, then text — this gives Claude
    the document context before the user question, which tends to improve
    grounding on long PDFs. Change the order below if you prefer otherwise.
    """
    content: list[dict] = []

    if pdfs:
        content.extend(load_pdf(p) for p in pdfs)
    if images:
        content.extend(load_image(i) for i in images)

    content.append({"type": "text", "text": prompt})

    return {"role": "user", "content": content}
