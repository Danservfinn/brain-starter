---
name: brain-ingest
description: Capture raw sources and synthesize durable Brain wiki pages with provenance, links, index updates, and log entries.
---

# Brain Ingest

Use this skill when adding source material to a Brain vault.

## Workflow

1. Read `AGENTS.md`, `CLAUDE.md`, `index.md`, and `WORK-SCOPE.md` if present.
2. Register local source files with `brain-kit raw add`.
3. Create or update synthesized pages under `entities/`, `projects/`, `infrastructure/`, `concepts/`, or `analyses/`.
4. Link related pages with `[[wikilinks]]`.
5. Run `brain-kit index . --write` if new durable pages were added.
6. Append `log.md` with a concise operation entry.
7. Run `brain-kit doctor .`.

## Safety

- Do not capture secrets, credentials, private keys, `.env` files, session cookies, or customer credentials.
- In work-scoped vaults, customer/work material is allowed only when employer policy permits local-only storage.
- Do not publish or sync raw sources unless explicitly approved.

## Commands

```bash
brain-kit raw add /path/to/source --root . --kind file --notes "Why this source matters"
brain-kit index . --write
brain-kit doctor .
brain-kit graphify . --promote
```
