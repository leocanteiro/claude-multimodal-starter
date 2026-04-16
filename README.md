# claude-multimodal-starter

A batteries-included starter kit for building multimodal applications with the
[Anthropic Claude API](https://docs.anthropic.com/). Send text, images, and
PDFs to Claude in a single request, stream responses, and track token cost —
without the boilerplate.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why this exists

The official Anthropic SDK is great, but every new project ends up
re-implementing the same glue: loading images from mixed sources (URL, local
path, base64), handling PDF document blocks, choosing the right content-block
shape, and wiring up streaming with cost reporting.

This repo is the glue, extracted and cleaned up. Drop it into a new project,
set one env var, and you're calling Claude with multimodal inputs in four
lines of code.

## Features

- **One-call multimodal** — mix text, images (URL / file / bytes), and PDFs in
  a single `ask()` call.
- **Streaming** — iterate over the response as it's generated, with a tiny
  helper that hides the low-level event model.
- **Cost reporting** — every response returns input / output token counts and
  an estimated USD cost based on the current Sonnet / Opus / Haiku pricing.
- **Media helpers** — accept a URL, a `Path`, or raw `bytes`; the library
  figures out the MIME type and encodes for you.
- **Zero magic** — it's a thin wrapper over the official SDK. You can drop
  down to `self.client` any time.

## Quick start

```bash
git clone https://github.com/leocanteiro/claude-multimodal-starter.git
cd claude-multimodal-starter
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env                               # then edit .env and set ANTHROPIC_API_KEY
python examples/text_only.py
```

## Usage

### Text only

```python
from claude_multimodal import ClaudeClient

claude = ClaudeClient()
response = claude.ask("Summarize the theory of relativity in one tweet.")
print(response.text)
print(f"Cost: ${response.cost_usd:.4f}")
```

### Text + image (URL or local file)

```python
response = claude.ask(
    "What's in this image? Describe it in two sentences.",
    images=["https://upload.wikimedia.org/wikipedia/commons/4/47/PNG_transparency_demonstration_1.png"],
)
print(response.text)
```

### Text + PDF

```python
response = claude.ask(
    "Extract all action items from this meeting transcript PDF.",
    pdfs=["./docs/meeting_2026_03.pdf"],
)
print(response.text)
```

### Multiple inputs in one call

```python
response = claude.ask(
    "Compare the diagram in the image with the specification in the PDF. "
    "List any inconsistencies.",
    images=["./diagrams/architecture.png"],
    pdfs=["./specs/requirements.pdf"],
)
```

### Streaming

```python
for chunk in claude.stream("Write a short poem about APIs."):
    print(chunk, end="", flush=True)
```

### Choose a different model

```python
claude = ClaudeClient(model="claude-opus-4-20250514")  # for deep reasoning
claude = ClaudeClient(model="claude-haiku-4-20250514") # for fast/cheap tasks
```

## Examples

See `examples/` for runnable scripts:

| File | What it shows |
|---|---|
| `examples/text_only.py` | Minimal "hello world" call |
| `examples/with_image.py` | Image analysis (URL + local file) |
| `examples/with_pdf.py` | PDF document Q&A |
| `examples/streaming.py` | Streaming response to stdout |

## Supported inputs

| Type | Sources | Max size |
|---|---|---|
| Images | HTTPS URL, local file path, `bytes` | 5 MB per image, up to 20 images per request |
| PDFs | HTTPS URL, local file path, `bytes` | 32 MB, up to 100 pages |
| Text | `str` | Model context window (200k tokens on Sonnet / Opus) |

## Cost awareness

Every `ask()` response includes a `cost_usd` field computed from current
Anthropic pricing (Apr 2026). If you want to budget, check it before
continuing:

```python
response = claude.ask("...")
if response.cost_usd > 0.10:
    print("Expensive call, review prompt")
```

Pricing tiers are defined in `src/claude_multimodal/pricing.py` — update the
dict when Anthropic changes pricing.

## Architecture

```
claude_multimodal/
├── client.py     # ClaudeClient, ask(), stream()
├── media.py      # load_image(), load_pdf() — URL / path / bytes → content block
├── messages.py   # build_content(), normalize text+images+pdfs into the API shape
├── pricing.py    # per-model USD/1M-token rates + estimator
└── cli.py        # `python -m claude_multimodal "your prompt" --image foo.png`
```

## Contributing

Issues and PRs welcome. Keep it small — this is a starter, not a framework.

## License

MIT. See [LICENSE](LICENSE).

---

Built by [Leonardo Canteiro](https://github.com/leocanteiro) while shipping
production LLM workflows. If you're building something similar and want to
chat, reach me on [LinkedIn](https://www.linkedin.com/in/leonardo-canteiro-2027302b8/).
