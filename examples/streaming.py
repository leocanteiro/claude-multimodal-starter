"""Stream a Claude response to stdout as it is generated."""

import sys

from claude_multimodal import ClaudeClient


def main() -> None:
    claude = ClaudeClient()
    for chunk in claude.stream(
        "Write a 200-word explainer for a non-technical CEO on why LLM APIs "
        "have different input/output token prices."
    ):
        sys.stdout.write(chunk)
        sys.stdout.flush()
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
