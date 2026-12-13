# Architecture

`brain` has three layers.

## 1. Markdown Brain

The vault is an Obsidian-compatible Markdown wiki:

- `index.md` is the catalog.
- `home.md` is the dashboard.
- `hot.md` is the read-first operating cache.
- `todo.md` is the task surface.
- `log.md` is the operation ledger.
- `AGENTS.md`, `CLAUDE.md`, and `HERMES.md` are agent-facing operating contracts.
- typed pages live in `entities/`, `projects/`, `infrastructure/`, `concepts/`, and `analyses/`.

Durable pages use flat YAML frontmatter so Obsidian Bases, simple scripts, and LLM agents can all read the same schema.

Obsidian is optional. It is a useful UI, but Codex, Claude Code, and Hermes-style agents can operate directly on Markdown with `brain-kit`.

## 2. Agent Loop

Agent-ready vaults include:

- `operations/inbox/` for local task intake;
- `operations/tasks/` for durable task notes;
- `operations/receipts/` for completed-work receipts;
- `operations/telemetry/` and `status/` for non-secret local state;
- `queue/` for optional file-based dispatch.

`brain-kit agent doctor --root .` validates that this contract is present.

## 3. Source Capture

Raw sources are kept separate from synthesized pages.

`brain-kit raw add` copies or registers a source under `raw/` and records:

- stable source id;
- local path;
- kind;
- privacy tier;
- capture timestamp;
- optional URL;
- SHA-256 checksum;
- v1 provenance fields for artifacts, pages touched, links added, timestamps, and verification;
- ingest status;
- target wiki pages.

This keeps provenance durable without forcing raw documents to become the knowledge model.

## 4. Generated Graph

`brain-kit graphify` creates Graphify-style artifacts:

- `graphify-out/GRAPH_REPORT.md`;
- `graphify-out/graph.json`;
- `graphify-out/graph.html`;
- `graphify-out/summary.json`.

The default extractor is deterministic and local:

- document nodes from Markdown files;
- heading nodes from H1-H3;
- wikilink nodes from `[[links]]`;
- tag nodes from frontmatter and inline tags;
- edges for headings, wikilinks, and tags.

The graph is useful for navigation and discovery. It is not the source of truth.

## Optional Extensions

Production deployments can add:

- semantic/vector search;
- MCP server over `graph.json`;
- Hermes or other local agent runtimes;
- publishing pipeline for explicit-public pages;
- private index for local-only material;
- LLM-assisted ingest and synthesis;
- scheduled graph refresh.

Those are intentionally not mandatory for the starter kit.
