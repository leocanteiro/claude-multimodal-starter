"""Command-line entry point.

Usage:

    python -m claude_multimodal "summarize the attached PDF" --pdf report.pdf
    python -m claude_multimodal "what's in this picture?" --image photo.jpg --image photo2.jpg
    python -m claude_multimodal "hi" --stream
"""

from __future__ import annotations

import argparse
import sys

from .client import ClaudeClient


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="claude-multimodal",
        description="Call Claude with text + optional images + optional PDFs.",
    )
    p.add_argument("prompt", help="The prompt to send.")
    p.add_argument("--image", action="append", default=[], help="Image URL or path. Can be repeated.")
    p.add_argument("--pdf", action="append", default=[], help="PDF URL or path. Can be repeated.")
    p.add_argument("--model", default=None, help="Override the default model.")
    p.add_argument("--max-tokens", type=int, default=None, help="Max output tokens.")
    p.add_argument("--system", default=None, help="Optional system prompt.")
    p.add_argument("--stream", action="store_true", help="Stream the response to stdout.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    claude = ClaudeClient(model=args.model) if args.model else ClaudeClient()

    if args.stream:
        for chunk in claude.stream(
            args.prompt,
            images=args.image or None,
            pdfs=args.pdf or None,
            max_tokens=args.max_tokens,
            system=args.system,
        ):
            sys.stdout.write(chunk)
            sys.stdout.flush()
        sys.stdout.write("\n")
        return 0

    response = claude.ask(
        args.prompt,
        images=args.image or None,
        pdfs=args.pdf or None,
        max_tokens=args.max_tokens,
        system=args.system,
    )
    print(response.text)
    print(
        f"\n[{response.model}] "
        f"in={response.input_tokens} out={response.output_tokens} "
        f"cost=${response.cost_usd:.4f}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
