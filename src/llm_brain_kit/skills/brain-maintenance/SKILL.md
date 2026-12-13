---
name: brain-maintenance
description: Maintain a Brain vault with doctor checks, index refreshes, graph refreshes, stale page review, and receipts.
---

# Brain Maintenance

Use this skill for periodic Brain cleanup and health checks.

## Checks

```bash
brain-kit doctor .
brain-kit agent doctor --root .
brain-kit privacy audit --root .
brain-kit index . --write
brain-kit graphify . --promote
```

## Routine

- Fix schema errors before link or prose cleanup.
- Preserve `created` dates and set `updated` to today on material page edits.
- Add useful `[[wikilinks]]` between durable pages.
- Keep `graphify-out/` generated.
- Record meaningful maintenance in `log.md` or `operations/receipts/`.
