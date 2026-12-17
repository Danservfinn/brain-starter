# Brain Wiki Schema

Use canonical Markdown to answer questions and complete requested vault maintenance. Keep read-only work scoped to the answer. For edits, verify the page, links, index and log, run the applicable doctor and privacy checks, repair failures and report remaining gaps.

## Directory Structure

```text
brain/
├── AGENTS.md
├── CLAUDE.md
├── HERMES.md
├── index.md
├── home.md
├── hot.md
├── todo.md
├── log.md
├── raw/
│   ├── .manifest.json
│   ├── assets/
│   ├── cleaned/
│   └── sources/
├── entities/
├── projects/
├── infrastructure/
├── concepts/
├── analyses/
├── docs/plans/
├── folds/
├── dashboards/
├── operations/
│   ├── inbox/
│   ├── tasks/
│   ├── receipts/
│   └── telemetry/
├── queue/
├── status/
├── receipts/
└── graphify-out/
```

## Conventions

- All durable wiki pages use flat YAML frontmatter.
- `index.md`, `home.md`, `hot.md`, `todo.md`, `log.md`, `AGENTS.md`, `CLAUDE.md`, and `HERMES.md` are operating pages and do not need frontmatter.
- Internal links use Obsidian `[[wikilinks]]`.
- Dates use ISO 8601 format: `YYYY-MM-DD`.
- File names are kebab-case.
- Markdown remains canonical. `graphify-out/` is generated.

## Page Types

| Type | Directory |
|------|-----------|
| `entity` | `entities/` |
| `project` | `projects/` |
| `infrastructure` | `infrastructure/` |
| `concept` | `concepts/` |
| `analysis` | `analyses/` |

## Required Frontmatter

```yaml
---
type: concept
status: active
updated: {{today}}
created: {{today}}
sources: 0
tags: [brain]
---
```

`status` values: `active`, `maintenance`, `stalled`, `archived`, `exploratory`.

## Source Capture

Prefer stable raw sources in `raw/`, registered with:

```bash
brain-kit raw add /path/to/source --root . --kind file --notes "Why this source matters"
```

Use synthesized wiki pages for conclusions. Do not make raw captures carry the whole knowledge model.

Use `--privacy-tier public|public_safe|private|hard_private|mixed` to mark source sensitivity. Default to `private` unless the source is clearly public.

## Agent Contract

Validate agent-facing files and directories with:

```bash
brain-kit agent doctor --root .
```

Codex uses `AGENTS.md`, Claude Code uses `CLAUDE.md`, and Hermes-style agents use `HERMES.md`. All agents should check `hot.md`, `index.md`, and `operations/inbox/` before making durable changes.

## Graph Layer

Refresh generated graph artifacts with:

```bash
brain-kit graphify . --promote
```

Use graph results as navigation hints:

```bash
brain-kit graph search "topic" --root .
brain-kit graph neighbors "topic" --root .
brain-kit graph path "topic a" "topic b" --root .
```

## Privacy

Never graph-index or publish `hard-private/`, secrets, `.env` files, private keys, raw financial records, medical records, tax records, credentials, or raw personal communications.

Run before syncing or publishing:

```bash
brain-kit privacy audit --root .
```
