"""claude-multimodal-starter — a thin, opinionated wrapper over the Anthropic
SDK for multimodal (text + image + PDF) workflows.

Basic usage:

    from claude_multimodal import ClaudeClient

    claude = ClaudeClient()
    response = claude.ask("Describe this image.", images=["./photo.jpg"])
    print(response.text)
    print(f"Cost: ${response.cost_usd:.4f}")
"""

from .client import ClaudeClient, ClaudeResponse
from .media import load_image, load_pdf
from .pricing import estimate_cost

__all__ = [
    "ClaudeClient",
    "ClaudeResponse",
    "load_image",
    "load_pdf",
    "estimate_cost",
]

__version__ = "0.1.0"
