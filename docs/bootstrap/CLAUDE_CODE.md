# Claude Code Bootstrap Prompt

```text
Install Brain from https://github.com/Danservfinn/brain-starter.git and initialize a local agent-ready vault for Claude Code.

Steps:
1. Install `brain-kit` with `pipx install git+https://github.com/Danservfinn/brain-starter.git`; if pipx is unavailable, use `uv tool install git+https://github.com/Danservfinn/brain-starter.git`.
2. If `~/brain` does not exist, run:
   `brain-kit init ~/brain --agent claude --name "My Brain" --owner "$(whoami)"`
3. Run:
   `brain-kit doctor ~/brain`
   `brain-kit agent doctor --root ~/brain`
   `brain-kit privacy audit --root ~/brain`
   `brain-kit graphify ~/brain --promote`
4. Install Claude Code skills:
   `brain-kit skills install --target claude`
5. Report the vault path, installed skills, and next useful commands.

Rules:
- Do not overwrite an existing vault without asking.
- Do not copy secrets, credentials, private keys, session cookies, raw `.env` values, financial records, medical records, legal records, or tax records into the vault.
- Obsidian is optional; Markdown plus `brain-kit` is enough for Claude Code.
```
