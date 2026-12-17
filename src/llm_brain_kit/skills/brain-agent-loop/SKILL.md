---
name: brain-agent-loop
description: Operate a local Brain vault as an agent loop with inbox, queue, receipts, verification, and privacy checks.
---

# Brain Agent Loop

Use this skill when Codex, Claude Code, or a Hermes-style agent is asked to work from a Brain vault.

## Loop

1. Read `hot.md`, `index.md`, `todo.md`, and `operations/inbox/`.
2. Match the request to the inbox and `queue/`. Resolve dependencies and finish the authorized task.
3. Capture sources before synthesizing claims.
4. Update durable wiki pages, `index.md`, and `log.md` when needed.
5. Write a receipt in `operations/receipts/`.
6. Read back the changed Markdown and links. Run the applicable doctor and privacy checks, fix errors, then verify again. Record outcomes and gaps in the receipt. Refresh the graph only for verified durable changes within the approved scope.

## Commands

```bash
brain-kit doctor .
brain-kit agent doctor --root .
brain-kit privacy audit --root .
brain-kit graphify . --promote
```

## Rules

- Markdown remains canonical.
- Do not store secrets, credentials, tokens, private keys, session cookies, or raw `.env` values.
- Do not publish, sync, delete, or externally send vault contents without explicit approval.
- Keep generated graph artifacts as navigation aids, not source of truth.
