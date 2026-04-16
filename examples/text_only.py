"""Minimal "hello world" call to Claude — pure text, no media."""

from claude_multimodal import ClaudeClient


def main() -> None:
    claude = ClaudeClient()
    response = claude.ask("Summarize the theory of relativity in one tweet.")

    print(response.text)
    print()
    print(f"model: {response.model}")
    print(f"tokens: in={response.input_tokens} out={response.output_tokens}")
    print(f"cost:   ${response.cost_usd:.4f}")


if __name__ == "__main__":
    main()
