---
name: brain-search
description: Search and navigate a Brain vault using index.md, rg, and generated graph artifacts before reading source pages.
---

# Brain Search

Use this skill when answering questions from a Brain vault.

## Search Order

1. Read `index.md` for catalog context.
2. Run graph queries for navigation hints:

```bash
brain-kit graph search "query" --root .
brain-kit graph neighbors "query" --root .
brain-kit graph path "topic a" "topic b" --root .
```

3. Use `rg` for exact terms.
4. Read the relevant Markdown pages.
5. Answer with `[[wikilinks]]` where useful.

## Important

- Graph results are hints, not authority.
- Markdown pages and raw sources are canonical.
- In work-scoped vaults, do not quote or export customer/work data outside the approved local context.
