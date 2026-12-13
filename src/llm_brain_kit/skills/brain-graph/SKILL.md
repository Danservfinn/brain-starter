---
name: brain-graph
description: Refresh and query Brain's generated graph layer safely, treating it as a local navigation aid.
---

# Brain Graph

Use this skill when maintaining or consulting `graphify-out/`.

## Refresh

```bash
brain-kit graphify . --promote
brain-kit graph info --root .
```

## Query

```bash
brain-kit graph search "topic" --root .
brain-kit graph neighbors "topic" --root .
brain-kit graph top --root .
brain-kit graph communities --root .
brain-kit graph path "topic a" "topic b" --root .
```

## Rules

- Markdown remains canonical.
- `graphify-out/` is generated.
- Do not include secrets or explicitly excluded private paths.
- In work-scoped vaults, keep generated artifacts local unless employer policy approves a destination.
