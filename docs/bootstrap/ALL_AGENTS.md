# All Agents Bootstrap Prompt

```text
Install Brain from https://github.com/Danservfinn/brain-starter.git and initialize a local agent-ready vault for Codex, Claude Code, and a generic Hermes-style agent.

Steps:
1. Install `brain-kit` with `pipx install git+https://github.com/Danservfinn/brain-starter.git`; if pipx is unavailable, use `uv tool install git+https://github.com/Danservfinn/brain-starter.git`.
2. If `~/brain` does not exist, run:
   `brain-kit init ~/brain --agent all --name "My Brain" --owner "$(whoami)"`
3. Run:
   `brain-kit doctor ~/brain`
   `brain-kit agent doctor --root ~/brain`
   `brain-kit privacy audit --root ~/brain`
   `brain-kit graphify ~/brain --promote`
4. Install agent skills for installed tools:
   `brain-kit skills install --target codex`
   `brain-kit skills install --target claude`
5. Run `brain-kit skills list` and report the installed skills.

Rules:
- Do not overwrite an existing vault without asking.
- Do not copy secrets, credentials, private keys, session cookies, raw `.env` values, financial records, medical records, legal records, or tax records into the vault.
- Obsidian is optional; it is a nice UI, not a required runtime.
```
