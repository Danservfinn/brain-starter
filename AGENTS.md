# Repository Instructions

Deliver a public-safe starter kit for an LLM-maintained Obsidian brain wiki. Match changes to a documented CLI or template outcome. Verify with `python -m unittest discover -s tests` as in CI. For scaffold changes, inspect a fresh disposable vault and exercise the affected commands. Correct failures and rerun the checks. Report any platform or integration left unverified.

- Keep examples generic; do not copy private vault contents, credentials, telemetry, contact records, financial documents, tax records, or machine-specific paths.
- Prefer deterministic local tooling over network calls.
- Markdown remains the canonical source of truth. Generated graph artifacts are navigation aids.
- Preserve the CLI contract documented in `README.md`.
- When changing CLI behavior, update tests and docs.
- Do not add dependencies unless the feature materially needs them.
- Keep templates portable across macOS, Linux, and WSL.
