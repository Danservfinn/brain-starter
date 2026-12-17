# Codex Bootstrap Prompt

```text
Install Brain from https://github.com/Danservfinn/brain-starter.git and initialize a local agent-ready vault for Codex.

Confirm the target and existing installation first. Reuse compatible tools and an existing vault. Global installation, skill installation and graph promotion must be within the user’s authorization. Continue independent checks when a step is blocked.

1. If missing, install `brain-kit` with `pipx install git+https://github.com/Danservfinn/brain-starter.git`; if pipx is unavailable, use `uv tool install git+https://github.com/Danservfinn/brain-starter.git`.
2. If `~/brain` does not exist, run:
   `brain-kit init ~/brain --agent codex --name "My Brain" --owner "$(whoami)"`
3. Run:
   `brain-kit doctor ~/brain`
   `brain-kit agent doctor --root ~/brain`
   `brain-kit privacy audit --root ~/brain`
   Repair authorized failures, then repeat the checks. Only after a clean privacy audit, run `brain-kit graphify ~/brain --promote` within scope.
4. Install Codex skills:
   `brain-kit skills install --target codex`
5. Read back the operating files and installed skills. Report the vault path, verified skills, command outcomes, any outstanding steps and next useful commands.

Rules:
- Do not overwrite an existing vault without asking.
- Do not copy secrets, credentials, private keys, session cookies, raw `.env` values, financial records, medical records, legal records, or tax records into the vault.
- Obsidian is optional. Markdown plus `brain-kit` is enough for Codex.
```
