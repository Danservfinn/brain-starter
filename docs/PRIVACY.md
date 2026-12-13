# Privacy

The starter kit is local-first and avoids network or LLM calls by default.

Obsidian is optional and local. The agent integrations are file-based instructions and `brain-kit` commands for Codex, Claude Code, or a generic Hermes-style agent.

## Default Exclusions

Generated graph artifacts skip sensitive-looking paths, including:

- `hard-private/`;
- `.env`;
- secrets, credentials, passwords, tokens, API keys;
- banking, tax, financial, medical, and legal paths.

The graph builder also scans generated artifacts for obvious credential patterns before reporting success.

## Recommended Vault Tiers

| Tier | Use | Default Behavior |
|------|-----|------------------|
| ordinary wiki | durable non-sensitive project/entity/concept knowledge | indexed locally |
| raw sources | immutable evidence and attachments | manifest only unless synthesized |
| hard-private | sensitive local-only material | excluded from graph/publish workflows |
| public stubs | sanitized shareable summaries | explicit opt-in |

## Do Not Save

Do not save secrets, credentials, tokens, private keys, session cookies, raw `.env` files, seed phrases, or raw personal communications.

Do not publish raw financial, medical, legal, tax, banking, or contact records.

## LLM Calls

The base CLI does not call LLM APIs. If an installation adds LLM-assisted ingest, the caller should pass structured source metadata with privacy class and block external calls for private/hard-private sources.

## Pre-Sync Audit

Run before publishing, syncing, exporting, or sharing generated artifacts:

```bash
brain-kit privacy audit --root .
```

Warnings about sensitive local-only paths are prompts for human review. Secret-looking content is a hard stop.
