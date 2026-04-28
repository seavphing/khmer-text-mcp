# khmer-text-mcp

A small [Model Context Protocol](https://modelcontextprotocol.io) server exposing utilities for working with Khmer text — Unicode normalization, numeral conversion, script analysis, and Riel formatting.

Built for agents and pipelines handling Cambodian-language input: forms, OCR output, chat messages, invoices.

## Why this exists

Khmer Unicode has well-known traps. Combining-mark ordering is non-trivial, NFC alone doesn't catch every malformed cluster, copy-paste between messaging apps tends to leak zero-width characters, and most LLM tooling treats Khmer text as opaque blobs. This server exposes a small, deterministic toolkit so an agent can preprocess Khmer input *before* it reaches an embedding model, an OCR pipeline, or a downstream API where mistakes get expensive.

It does not try to be a translator, a tokenizer for ML training, or a full NLP suite. It does the boring, correct things on the way in.

## Install

Requires Python 3.11+.

```bash
git clone https://github.com/<your-handle>/khmer-text-mcp.git
cd khmer-text-mcp
pip install -e .
```

## Configure

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or the equivalent on your platform:

```json
{
  "mcpServers": {
    "khmer-text": {
      "command": "python",
      "args": ["-m", "khmer_text.server"]
    }
  }
}
```

### Claude Code

```bash
claude mcp add khmer-text -- python -m khmer_text.server
```

## Tools

| Tool | Purpose |
| --- | --- |
| `khmer_to_arabic_numerals` | Convert ០-៩ → 0-9 (extracting numbers from Khmer text) |
| `arabic_to_khmer_numerals` | Convert 0-9 → ០-៩ (rendering for Khmer-language UIs) |
| `normalize_khmer` | NFC + zero-width strip + Coeng deduplication |
| `analyze_khmer_text` | Char-class stats and dominant-script detection |
| `format_khmer_riel` | Format amount as KHR — `៛ 1,000` or `៛ ១,០០០` |

## Example

```
> analyze_khmer_text("ខ្ញុំឈ្មោះ Peter និងមានអាយុ ៣០")

{
  "length": 26,
  "khmer_chars": 16,
  "latin_chars": 5,
  "arabic_digits": 0,
  "khmer_digits": 2,
  "coeng_markers": 2,
  "dominant_script": "mixed"
}
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check src/ tests/
mypy src/
```

## License

MIT
