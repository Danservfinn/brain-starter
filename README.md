# Brain

`brain` is an installable starter repo for building a local LLM-maintained Obsidian brain wiki from scratch.

It packages the patterns behind Daniel's Brain system without copying private vault contents:

- schema-driven Markdown wiki pages with flat YAML frontmatter;
- `[[wikilinks]]`, `index.md`, `home.md`, `hot.md`, `log.md`, and `todo.md`;
- raw source capture with checksums and a manifest;
- deterministic linting and index checks;
- monthly fold rollups for high-churn logs;
- Graphify-style generated artifacts: `graphify-out/GRAPH_REPORT.md`, `graph.json`, `graph.html`, and `summary.json`;
- local graph query commands for search, neighbors, top nodes, communities, and shortest paths;
- LLM agent instructions for autonomous wiki maintenance across Codex, Claude Code, and generic Hermes-style agents;
- bundled Claude Code/Codex skills for wiki operation, ingest, search, graph maintenance, and work-safety guardrails;
- Obsidian dashboard templates.

Obsidian is optional. The vault is plain Markdown, so Codex, Claude Code, and local agents can operate directly on the files with `brain-kit`.

## Install

From a GitHub repo:

```bash
pipx install git+https://github.com/Danservfinn/brain-starter.git
```

Or with `uv`:

```bash
uv tool install git+https://github.com/Danservfinn/brain-starter.git
```

From a local checkout:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

## One-Shot Agent Prompt

Copy and paste this into Codex, Claude Code, or another local coding agent to install Brain start to finish:

```text
Install and initialize Brain on this machine from the public GitHub repo.

Goal:
- Install the `brain-kit` CLI from `https://github.com/Danservfinn/brain-starter.git`.
- Create a new local Brain vault at `~/brain`.
- Name the vault "My Brain" unless I already have a better local user/profile name available.
- Use my local OS username as the owner unless I provide a different owner.
- Run the built-in validation and generate the initial graph artifacts.
- Install bundled Brain skills into Claude Code if Claude Code is available, otherwise install them into Codex if Codex is the active local agent environment.
- Show me the final commands I can use next.

Constraints:
- Do not overwrite an existing `~/brain` vault without stopping and asking first.
- Do not copy secrets, `.env` files, private keys, credentials, tax records, banking records, medical records, legal records, or raw personal communications into the vault.
- Prefer `pipx` if installed, then `uv tool`, then a private virtualenv under `~/.local/share/brain/venv`.
- Do not make network calls other than installing from the GitHub repo unless I explicitly approve them.
- Treat generated `graphify-out/` files as navigation aids; Markdown remains the source of truth.

Steps:
1. Check whether `brain-kit` is already installed with `brain-kit --version`.
2. If missing, install it from `git+https://github.com/Danservfinn/brain-starter.git` using `pipx`, `uv tool`, or a private virtualenv fallback.
3. If `~/brain` does not exist, run:
   `brain-kit init ~/brain --agent all --name "My Brain" --owner "$(whoami)"`
4. Run:
   `brain-kit doctor ~/brain`
   `brain-kit agent doctor --root ~/brain`
   `brain-kit privacy audit --root ~/brain`
   `brain-kit graphify ~/brain --promote`
   `brain-kit graph info --root ~/brain`
   `brain-kit graph search "project" --root ~/brain`
5. Install bundled Brain skills:
   - If Claude Code is available or `~/.claude/skills` exists, run:
   `brain-kit skills install --target claude`
   - If Codex is available or `~/.codex/skills` exists, also run:
   `brain-kit skills install --target codex`
6. Run `brain-kit skills list` and report the bundled skills.
7. If all checks pass, tell me the vault path, the install method used, whether skills were installed, and the next useful commands.
8. If anything fails, diagnose the specific failure and stop before destructive changes.
```

## Work-Scoped Brain

For an employer-approved work laptop, keep a separate work vault:

```bash
brain-kit init ~/work-brain --work --name "Work Brain" --owner "$(whoami)"
brain-kit doctor ~/work-brain
brain-kit graphify ~/work-brain --promote
```

`--work` adds `WORK-SCOPE.md` and appends work-vault guardrails to `AGENTS.md`. It does not ingest existing files.

Copy and paste this into a local coding agent for a work-safe setup:

```text
Install Brain from https://github.com/Danservfinn/brain-starter.git and initialize a work-scoped vault at ~/work-brain.

Use employer-safe defaults:
- Name: "Work Brain"
- Owner: my OS username
- Use `brain-kit init ~/work-brain --work --name "Work Brain" --owner "$(whoami)"`.
- Do not touch or create ~/brain.
- Do not ingest any existing files yet.
- Do not copy secrets, .env files, credentials, private keys, session cookies, customer credentials, or personal material.
- Customer data, private work communications, regulated data, proprietary documents, tickets, emails, and source code may be stored only when employer policy explicitly allows local-only storage.
- Do not push, publish, or sync this vault anywhere unless employer policy explicitly approves that destination.
- Run brain-kit doctor ~/work-brain.
- Run brain-kit graphify ~/work-brain --promote.
- Install bundled Brain skills into Claude Code with `brain-kit skills install --target claude`.
- Show me the final vault path, install method, validation result, skill install result, and next commands.

If ~/work-brain already exists, stop and ask before overwriting anything.
```

Copy and paste this into Claude Code on a work laptop to install the work-scoped vault and Brain skills:

```text
Install Brain skills for a work-scoped local Brain vault.

Use the public repo:
https://github.com/Danservfinn/brain-starter.git

Steps:
1. Check whether `brain-kit` is installed:
   `brain-kit --version`

2. If missing, install it with the safest available method:
   - prefer `pipx install git+https://github.com/Danservfinn/brain-starter.git`
   - otherwise use `uv tool install git+https://github.com/Danservfinn/brain-starter.git`
   - otherwise create a private venv under `~/.local/share/brain/venv`

3. Initialize a work-scoped vault only if `~/work-brain` does not already exist:
   `brain-kit init ~/work-brain --work --name "Work Brain" --owner "$(whoami)"`

4. Install bundled Brain skills into Claude Code:
   `brain-kit skills install --target claude`

5. Validate:
   `brain-kit doctor ~/work-brain`
   `brain-kit graphify ~/work-brain --promote`
   `brain-kit graph info --root ~/work-brain`
   `brain-kit skills list`

Rules:
- Do not touch or create `~/brain`.
- Do not overwrite an existing `~/work-brain`; ask first.
- Customer/work data may be stored only if employer policy permits local-only storage.
- Never store secrets, `.env`, credentials, private keys, session cookies, or customer credentials.
- Do not push, publish, or sync the vault anywhere.
- Report the install method, vault path, installed skills, and validation result.
```

## Agent-Ready Setup

Create a vault for one or more local agents:

```bash
brain-kit init ~/brain --agent all --name "My Brain" --owner "$(whoami)"
brain-kit doctor ~/brain
brain-kit agent doctor --root ~/brain
brain-kit privacy audit --root ~/brain
brain-kit graphify ~/brain --promote
```

Use `--agent codex`, `--agent claude`, `--agent hermes`, `--agent all`, or `--agent none`. The `hermes` profile is a generic local agent contract, not a private runtime install.

See [docs/FRIEND_BOOTSTRAP.md](docs/FRIEND_BOOTSTRAP.md) and the prompts in [docs/bootstrap](docs/bootstrap).

## Agent Skills

Brain ships a small public-safe skill bundle for Claude Code and Codex:

- `brain-agent-loop`
- `brain-wiki`
- `brain-ingest`
- `brain-search`
- `brain-graph`
- `brain-source-capture`
- `brain-maintenance`
- `brain-privacy-audit`
- `brain-hermes-bridge`
- `brain-work-safety`

Install into Claude Code:

```bash
brain-kit skills install --target claude
```

Install into Codex:

```bash
brain-kit skills install --target codex
```

List bundled skills:

```bash
brain-kit skills list
```

The skills are workflow instructions only. They do not install MCP servers, cloud sync, schedulers, vector databases, Hermes runtimes, or external LLM integrations.

## Create A Brain

```bash
brain-kit init ~/brain --agent all --name "My Brain" --owner "Your Name"
brain-kit doctor ~/brain
brain-kit agent doctor --root ~/brain
brain-kit privacy audit --root ~/brain
brain-kit graphify ~/brain --promote
brain-kit graph info --root ~/brain
brain-kit graph search "project" --root ~/brain
```

The generated vault opens directly in Obsidian. Markdown remains the source of truth; graph files are generated navigation aids.

## Common Commands

```bash
brain-kit init ~/brain --agent all
brain-kit doctor ~/brain
brain-kit lint ~/brain
brain-kit agent doctor --root ~/brain
brain-kit privacy audit --root ~/brain
brain-kit index ~/brain --write
brain-kit raw add ~/Downloads/source.pdf --root ~/brain --kind pdf --privacy-tier private --notes "Original source"
brain-kit fold ~/brain --month 2026-05 --write
brain-kit graphify ~/brain --promote
brain-kit graph neighbors "home" --root ~/brain
brain-kit graph path "home" "source capture" --root ~/brain
```

## Privacy Model

The kit is local-first and default-conservative:

- `hard-private/`, `.env`, credentials, tax, banking, and secret-looking paths are excluded from generated graph artifacts.
- raw sources are tracked by checksum, not sent anywhere.
- graph generation uses deterministic Markdown extraction by default and makes no network or LLM calls.
- optional external indexing, LLM synthesis, publishing, or MCP serving should be explicitly added per installation.

See [docs/PRIVACY.md](docs/PRIVACY.md) for the boundary.

## Repository Shape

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
├── queue/
├── status/
├── receipts/
├── scripts/
└── graphify-out/
```

## What This Is Not

This repo does not ship Daniel's private wiki, Kublai runtime, credentials, telemetry databases, or private source corpus. It gives another person the structure and command-line tooling to create the same kind of system on their own machine.
