---
name: brain-work-safety
description: Apply work-scoped Brain guardrails for local-only customer/work data, credential exclusion, and employer-policy boundaries.
---

# Brain Work Safety

Use this skill in any vault containing `WORK-SCOPE.md`.

## Allowed With Employer Approval

Customer context, proprietary documents, tickets, emails, source code, regulated data, and private work communications may be stored when employer policy explicitly permits local-only storage.

## Never Store

- Secrets
- `.env` files
- Tokens
- Passwords
- Private keys
- Session cookies
- Customer credentials
- Personal finance, legal, medical, tax, or private personal material

## Never Do Without Approval

- Push the vault to personal GitHub.
- Sync the vault to personal cloud storage.
- Publish generated graph artifacts.
- Send raw customer/work data to unapproved external tools.

## Agent Behavior

If a file or destination is ambiguous, stop and ask. Prefer summaries and links over copying large sensitive source material.
