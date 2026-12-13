---
name: brain-wiki
description: Maintain and query a Brain vault created by `brain-kit`, including schema-safe page edits, wikilinks, index updates, and log entries.
---

# Brain Wiki

Use this skill when working in a Brain vault created by `brain-kit`.

## First Read

1. Read `AGENTS.md`.
2. Read `CLAUDE.md`.
3. Read `index.md`.
4. If present, read `WORK-SCOPE.md` before ingesting or summarizing work/customer material.
5. Use `brain-kit graph search` or `brain-kit graph neighbors` as navigation hints before broad manual searches.

## Operating Rules

- Markdown is the source of truth.
- Generated `graphify-out/` artifacts are navigation aids only.
- Use Obsidian `[[wikilinks]]`.
- Preserve flat YAML frontmatter.
- Preserve `created`; update `updated` on material edits.
- Update `index.md` when durable pages are added.
- Append `log.md` for significant operations.

## Work-Scoped Vaults

If `WORK-SCOPE.md` exists:

- Treat the vault as employer-controlled work product.
- Customer/work data may be stored only when employer policy permits local-only storage.
- Never store secrets, `.env` files, credentials, private keys, session cookies, or customer credentials.
- Do not publish, sync, or push the vault unless employer policy explicitly approves the destination.

## Verification

Run the smallest relevant checks:

```bash
brain-kit doctor .
brain-kit graphify . --promote
brain-kit graph info --root .
```
