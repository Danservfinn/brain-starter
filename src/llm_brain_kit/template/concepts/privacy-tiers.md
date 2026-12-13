---
type: concept
status: active
updated: {{today}}
created: {{today}}
sources: 0
tags: [starter, privacy, local-first]
---

# Privacy Tiers

[[privacy-tiers]] describe what can be indexed, shared, or kept local-only.

## Defaults

- Public or ordinary wiki pages can be graph-indexed.
- `hard-private/` is local-only and excluded from generated artifacts.
- Credentials, `.env` files, tokens, banking, tax, medical, and raw personal communications are never copied into public outputs.
- Raw source files should be summarized into [[llm-wiki]] pages before publication.
- Run `brain-kit privacy audit --root .` before syncing, publishing, or exporting.

## Related

- [[generated-graph]]
- [[source-capture]]
