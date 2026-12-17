# LLM Brain Instructions

This vault is an LLM-maintained personal knowledge base.

Agent profile: `{{agent_mode}}`

## Core Rules

- Markdown is the source of truth.
- Use Obsidian-style `[[wikilinks]]` for internal links.
- Use flat YAML frontmatter on durable wiki pages.
- Do not write secrets, credentials, tokens, private keys, session cookies, or raw `.env` values into the vault.
- Keep private material in `hard-private/` if that directory is enabled locally; do not publish or graph-index it.
- Update `index.md` when adding durable pages.
- Append `log.md` for significant wiki operations.
- Prefer source capture in `raw/` plus synthesized pages in the wiki directories.
- Run `brain-kit agent doctor --root .` when checking whether this vault is ready for Codex, Claude Code, or a Hermes-style agent.
- Run `brain-kit privacy audit --root .` before publishing, syncing, or exporting vault contents.

## Directory Map

```text
entities/        top-level people, companies, teams, organizations
projects/        workstreams and products
infrastructure/  tools, services, runtimes, databases, hosts
concepts/        cross-cutting ideas, patterns, decisions
analyses/        filed research answers and reports
raw/             immutable source material and manifest
raw/cleaned/     cleaned derivatives of noisy sources
raw/sources/     source bundles grouped by capture
folds/           compact rollups for high-churn logs
dashboards/      Obsidian Bases and Canvas dashboards
operations/      local agent tasks, receipts, and telemetry
queue/           optional file-based task queue
status/          non-secret local state snapshots
receipts/        user-facing receipts and verification notes
graphify-out/    generated graph artifacts; not canonical
docs/plans/      implementation plans and design docs
```

## Frontmatter

```yaml
---
type: entity | project | infrastructure | concept | analysis
entity: example-entity
status: active
updated: YYYY-MM-DD
created: YYYY-MM-DD
sources: 0
tags: [brain]
---
```

Keep `created` stable. Set `updated` to today on every material edit.

## Workflows

### Ingest

1. Capture the raw source in `raw/` and register it with `brain-kit raw add --privacy-tier private`.
2. Create or update relevant synthesized wiki pages.
3. Add meaningful `[[wikilinks]]`.
4. Update `index.md`.
5. Append `log.md`.

### Query

1. Read `index.md`.
2. Use `brain-kit graph search` or `brain-kit graph neighbors` for navigation hints.
3. Read the relevant source pages.
4. Answer with `[[wikilinks]]` citations when useful.

### Lint

Run:

```bash
brain-kit doctor .
brain-kit agent doctor --root .
brain-kit privacy audit --root .
```

Fix schema errors first, then improve links and stale pages.

### Agent Loop

1. Read `hot.md`, then `index.md`, then `todo.md`.
2. Check `operations/inbox/` and `queue/` for local tasks.
3. Complete the requested task, including all dependent page, index and log updates. Continue independent work if a source is unavailable.
4. Write a receipt in `operations/receipts/` for meaningful work.
5. Run the lint and privacy checks above, correct failures and verify the saved Markdown. Refresh `graphify-out/` after durable page changes within the approved scope. Record any blocked check in the receipt.
