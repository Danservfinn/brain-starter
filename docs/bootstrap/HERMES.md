# Hermes Bootstrap Prompt

```text
Install Brain from https://github.com/Danservfinn/brain-starter.git and initialize a local agent-ready vault for a generic Hermes-style agent.

Steps:
1. Install `brain-kit` with `pipx install git+https://github.com/Danservfinn/brain-starter.git`; if pipx is unavailable, use `uv tool install git+https://github.com/Danservfinn/brain-starter.git`.
2. If `~/brain` does not exist, run:
   `brain-kit init ~/brain --agent hermes --name "My Brain" --owner "$(whoami)"`
3. Run:
   `brain-kit doctor ~/brain`
   `brain-kit agent doctor --root ~/brain`
   `brain-kit privacy audit --root ~/brain`
   `brain-kit graphify ~/brain --promote`
4. Read `~/brain/HERMES.md` and point the agent at `~/brain`.
5. Use `operations/inbox/` for tasks and `operations/receipts/` for completed-work receipts.

Rules:
- Do not overwrite an existing vault without asking.
- Do not install or assume a private Hermes runtime.
- Do not copy secrets, credentials, private keys, session cookies, raw `.env` values, financial records, medical records, legal records, or tax records into the vault.
- Obsidian is optional; Markdown plus `brain-kit` is enough for a local agent.
```
