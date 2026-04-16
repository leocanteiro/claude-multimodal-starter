"""High-level Claude client that handles multimodal inputs, streaming, and
cost estimation.

The design goal is that a new user can call ``ClaudeClient().ask(...)`` and
get back a single object with both the text and the money — no need to
understand the underlying SDK's event model.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterable, Iterator

from anthropic import Anthropic
from dotenv import load_dotenv

from .media import ImageInput, PDFInput
from .messages import build_user_message
from .pricing import estimate_cost

load_dotenv()

DEFAULT_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
DEFAULT_MAX_TOKENS = 2048


@dataclass
class ClaudeResponse:
    """Flat view of a Claude completion.

    Keep this simple — if you need the raw SDK object (tool_use blocks,
    stop_reason, etc.), look at ``.raw``.
    """

    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    raw: object  # the SDK's Message object

    def __str__(self) -> str:
        return self.text


class ClaudeClient:
    """Thin wrapper over :class:`anthropic.Anthropic`.

    >>> claude = ClaudeClient()
    >>> response = claude.ask("hi, in one word")
    >>> print(response.text)

    Pass any image / PDF source that ``media.load_*`` accepts:

    >>> claude.ask("describe", images=["./photo.jpg"])
    >>> claude.ask("summarize", pdfs=["https://example.com/doc.pdf"])
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str = DEFAULT_MODEL,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        system: str | None = None,
    ) -> None:
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY not set. Create a .env file or pass api_key=..."
            )
        self.client = Anthropic(api_key=key)
        self.model = model
        self.max_tokens = max_tokens
        self.system = system

    # --------- single-shot calls --------- #

    def ask(
        self,
        prompt: str,
        *,
        images: Iterable[ImageInput] | None = None,
        pdfs: Iterable[PDFInput] | None = None,
        max_tokens: int | None = None,
        system: str | None = None,
    ) -> ClaudeResponse:
        """Send a single prompt (optionally with media) and return the reply."""
        message = build_user_message(prompt, images=images, pdfs=pdfs)

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens or self.max_tokens,
            "messages": [message],
        }
        sys_prompt = system or self.system
        if sys_prompt:
            kwargs["system"] = sys_prompt

        response = self.client.messages.create(**kwargs)
        return self._to_response(response)

    # --------- streaming --------- #

    def stream(
        self,
        prompt: str,
        *,
        images: Iterable[ImageInput] | None = None,
        pdfs: Iterable[PDFInput] | None = None,
        max_tokens: int | None = None,
        system: str | None = None,
    ) -> Iterator[str]:
        """Yield text deltas as they arrive.

        For most callers this is all you need — it hides the ``event.type``
        branching the low-level stream exposes.
        """
        message = build_user_message(prompt, images=images, pdfs=pdfs)

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens or self.max_tokens,
            "messages": [message],
        }
        sys_prompt = system or self.system
        if sys_prompt:
            kwargs["system"] = sys_prompt

        with self.client.messages.stream(**kwargs) as stream:
            for chunk in stream.text_stream:
                yield chunk

    # --------- helpers --------- #

    def _to_response(self, sdk_response) -> ClaudeResponse:
        text = _extract_text(sdk_response)
        usage = sdk_response.usage
        return ClaudeResponse(
            text=text,
            model=sdk_response.model,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cost_usd=estimate_cost(
                sdk_response.model,
                usage.input_tokens,
                usage.output_tokens,
            ),
            raw=sdk_response,
        )


def _extract_text(sdk_response) -> str:
    """Concatenate text blocks from a Claude response, skipping tool_use."""
    parts = []
    for block in sdk_response.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return "".join(parts)
