---
name: brain-privacy-audit
description: Run Brain privacy checks before publishing, syncing, exporting, or graphing sensitive vault material.
---

# Brain Privacy Audit

Use this skill before any publish, sync, export, or remote sharing workflow.

## Command

```bash
brain-kit privacy audit --root .
```

## Blockers

- Secrets, credentials, tokens, private keys, session cookies, and raw `.env` values.
- Unapproved hard-private, banking, tax, medical, legal, or raw personal communication exports.
- Generated artifacts that contain secret-looking content.

## Guidance

Warnings about sensitive local-only paths are expected in private vaults. Treat them as review prompts. Secret-looking content is a hard stop.
