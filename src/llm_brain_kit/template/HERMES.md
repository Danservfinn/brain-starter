# Hermes Agent Contract

This file describes a generic local agent contract for a Hermes-style agent. It does not install or assume any private runtime.

## Role

Hermes may help maintain this Brain vault by reading Markdown, capturing sources, proposing tasks, and writing receipts. Markdown remains canonical.

## Read Order

1. `hot.md`
2. `index.md`
3. `todo.md`
4. `operations/inbox/`
5. Relevant wiki pages

## Work Loop

1. Read a task from `operations/inbox/` or `queue/`.
2. Capture source material in `raw/` before synthesizing durable claims.
3. Update wiki pages, `index.md`, and `log.md` when the change is significant.
4. Write a concise receipt in `operations/receipts/`.
5. Update `status/` only with non-secret operational state.

## Safety

- Never store secrets, credentials, tokens, private keys, session cookies, or raw `.env` values.
- Do not publish, sync, delete, or externally send vault contents without explicit approval.
- Keep hard-private material local-only and out of generated graph artifacts.
- Run `brain-kit privacy audit --root .` before any sync or publish workflow.

## Verification

Use these commands after meaningful changes:

```bash
brain-kit doctor .
brain-kit agent doctor --root .
brain-kit privacy audit --root .
brain-kit graphify . --promote
```
