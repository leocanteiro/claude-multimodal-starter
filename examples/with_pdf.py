"""PDF analysis example.

Claude supports PDFs up to 32 MB / 100 pages. Drop a PDF path below and ask
Claude any question about it. Common uses: extracting action items from
meeting notes, summarizing contracts, Q&A over long spec documents.
"""

from pathlib import Path

from claude_multimodal import ClaudeClient

PDF_PATH = Path("./sample.pdf")  # replace with your own PDF


def main() -> None:
    if not PDF_PATH.exists():
        print(
            f"Drop a PDF at {PDF_PATH.resolve()} to run this example. "
            "Try a meeting transcript or a short report."
        )
        return

    claude = ClaudeClient()
    response = claude.ask(
        "Extract the top three action items from this document. "
        "Return a numbered list with owner and deadline if mentioned.",
        pdfs=[PDF_PATH],
    )

    print(response.text)
    print(f"\n[{response.model}] cost=${response.cost_usd:.4f}")


if __name__ == "__main__":
    main()
