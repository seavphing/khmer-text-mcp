# CLAUDE.md

Notes for Claude Code when working in this repo.

## What this is

A Python MCP server (FastMCP) exposing Khmer text utilities. One module — `src/khmer_text/server.py`. No async, no DB, no network, no third-party services. All tools are pure functions of their inputs and must remain that way.

## Architecture rules

- All `@mcp.tool()` functions live in `server.py`.
- Helper functions and Unicode constants live at the top of the same module under a clearly labelled `# --- Unicode constants ---` block.
- **Magic codepoints are not allowed** in function bodies. Every Khmer codepoint or block range must be a named constant.
- **Do not add a tool that does I/O.** No filesystem, no HTTP, no database. If a feature seems to require it, stop and discuss before writing code.
- **Tool docstrings are LLM-facing.** They become the description shown to the agent calling the tool. Write them for the agent — what it's for, when to use it, what it returns — not as developer commentary.

## Khmer Unicode quick reference

- Khmer block: U+1780..U+17FF
- Khmer digits: U+17E0 (០) .. U+17E9 (៩)
- Coeng (subscript marker): U+17D2 — must be followed by a consonant. Doubled Coeng is a typing artifact, collapse it.
- NFC alone does not fix every malformed cluster. It fixes byte-level canonical equivalence; it does not fix semantically wrong sequences (e.g. vowel-before-consonant). Pair NFC with explicit reordering checks if you add new normalization paths.
- `len(s)` does not equal visible character count for Khmer. Combining marks each count as one codepoint.

## Commands

```bash
# Install in dev mode
pip install -e ".[dev]"

# Run tests
pytest

# Type check
mypy src/

# Lint
ruff check src/ tests/

# Run the server locally over stdio
python -m khmer_text.server
```

## Style

- Type hints on every function, including return types.
- `from __future__ import annotations` at the top of every module.
- Tests use plain `assert` — no fixtures unless something genuinely needs setup.
- Use `logging` to **stderr** for any diagnostic output. **Never print to stdout** — MCP uses stdout for protocol messages and a stray `print()` will silently break tool calls.

## Common pitfalls I have hit before

- **Print to stdout breaks the server silently.** No traceback, no error in the client — tool calls just stop working. Always use `logging` configured to stderr.
- **`@mcp.tool()` registers globally.** Importing `server.py` more than once (e.g. from a test that imports the module then re-imports under a different name) duplicates registrations. Tests should import once and reuse.
- **NFC normalization can change string length.** Don't normalize and then index by the pre-normalized offset.
- **`str.isalpha()` returns True for Khmer characters.** Use the explicit Khmer block check (`_is_khmer`) when you specifically mean "is this a Khmer character" — don't conflate with "is this a letter".

## Adding a new tool — checklist

1. Is it a pure function of its inputs? If no, stop.
2. Does it have an LLM-facing docstring describing *when* to use it, not just *what* it does?
3. Are all magic codepoints lifted to named constants?
4. Is there at least one test covering pure-Khmer input, mixed input, and an edge case (empty string, invalid input)?
