---
name: brain-hermes-bridge
description: Connect a generic Hermes-style local agent to a Brain vault through Markdown, inboxes, receipts, and safety checks.
---

# Brain Hermes Bridge

Use this skill when a Hermes-style local agent is pointed at a Brain vault.

## Contract

- Read `HERMES.md` first for local rules.
- Read tasks from `operations/inbox/` or `queue/`.
- Write completed-work receipts to `operations/receipts/`.
- Store only non-secret state in `status/` and `operations/telemetry/`.
- Use `brain-kit graph` commands for navigation hints.

## Verification

```bash
brain-kit agent doctor --root .
brain-kit privacy audit --root .
brain-kit doctor .
```

## Boundaries

This skill does not install a Hermes runtime, MCP server, scheduler, cloud sync, or messaging bridge. It only defines the local vault contract.
