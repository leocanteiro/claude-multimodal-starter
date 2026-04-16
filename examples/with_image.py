"""Image + text call. Accepts either a URL or a local file path."""

from claude_multimodal import ClaudeClient

# Pick any image — URL or local path both work
IMAGE_SOURCE = "https://upload.wikimedia.org/wikipedia/commons/4/47/PNG_transparency_demonstration_1.png"


def main() -> None:
    claude = ClaudeClient()
    response = claude.ask(
        "Describe this image in two sentences. Focus on what stands out visually.",
        images=[IMAGE_SOURCE],
    )

    print(response.text)
    print(f"\n[{response.model}] cost=${response.cost_usd:.4f}")


if __name__ == "__main__":
    main()
