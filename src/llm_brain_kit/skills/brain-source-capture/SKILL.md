---
name: brain-source-capture
description: Capture Brain source material with v1 provenance fields, privacy tiers, checksums, and synthesis targets.
---

# Brain Source Capture

Use this skill before turning external or local material into durable Brain pages.

## Capture

```bash
brain-kit raw add /path/to/source --root . --kind file --privacy-tier private --notes "Why this source matters"
```

Privacy tiers are `public`, `public_safe`, `private`, `hard_private`, and `mixed`. Default to `private` unless the source is clearly public.

## Synthesis

- Keep raw material in `raw/`.
- Put cleaned derivatives in `raw/cleaned/`.
- Write conclusions into `entities/`, `projects/`, `infrastructure/`, `concepts/`, or `analyses/`.
- Update `index.md` and `log.md` after significant synthesized changes.

## Safety

- Do not capture secrets, credentials, session cookies, private keys, or raw `.env` files.
- For hard-private material, store only local references and summaries that are safe for the vault policy.
- Run `brain-kit privacy audit --root .` before sync or publish.
