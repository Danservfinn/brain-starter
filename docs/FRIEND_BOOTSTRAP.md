# Friend Bootstrap

Brain is a local-first starter kit for an LLM-maintained Markdown/Obsidian vault. Obsidian is optional; Codex, Claude Code, and Hermes-style agents can work directly with the files and `brain-kit`.

## Install

```bash
pipx install git+https://github.com/Danservfinn/brain-starter.git
```

If `pipx` is unavailable:

```bash
uv tool install git+https://github.com/Danservfinn/brain-starter.git
```

## Create A Personal Brain

```bash
brain-kit init ~/brain --agent all --name "My Brain" --owner "$(whoami)"
brain-kit doctor ~/brain
brain-kit agent doctor --root ~/brain
brain-kit privacy audit --root ~/brain
brain-kit graphify ~/brain --promote
```

## Install Agent Skills

```bash
brain-kit skills install --target codex
brain-kit skills install --target claude
brain-kit skills list
```

Install the target you use. Installing both is fine when both tools are present.

## First Use

1. Open `~/brain` in Codex, Claude Code, Hermes, or Obsidian.
2. Read `hot.md`, `index.md`, and `todo.md`.
3. Add sources with `brain-kit raw add`.
4. Write durable knowledge into wiki pages.
5. Run doctor, privacy audit, and graphify after meaningful changes.

## Safety

Do not store secrets, raw `.env` files, credentials, private keys, session cookies, or customer credentials. Do not publish or sync a private vault until `brain-kit privacy audit --root ~/brain` passes and you have reviewed all warnings.
