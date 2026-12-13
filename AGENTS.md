# Repository Instructions

This repo packages a public-safe starter kit for an LLM-maintained Obsidian brain wiki.

- Keep examples generic; do not copy private vault contents, credentials, telemetry, contact records, financial documents, tax records, or machine-specific paths.
- Prefer deterministic local tooling over network calls.
- Markdown remains the canonical source of truth. Generated graph artifacts are navigation aids.
- Preserve the CLI contract documented in `README.md`.
- When changing CLI behavior, update tests and docs.
- Do not add dependencies unless the feature materially needs them.
- Keep templates portable across macOS, Linux, and WSL.
