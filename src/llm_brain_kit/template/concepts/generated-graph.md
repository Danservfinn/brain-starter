---
type: concept
status: active
updated: {{today}}
created: {{today}}
sources: 0
tags: [starter, graphify, graph]
---

# Generated Graph

The generated graph is a local navigation layer built from Markdown headings, tags, and `[[wikilinks]]`.

## Contract

- Markdown pages remain canonical.
- `graphify-out/GRAPH_REPORT.md`, `graph.json`, `graph.html`, and `summary.json` are generated artifacts.
- Query commands provide hints before broader wiki reading.
- Sensitive paths are excluded by default according to [[privacy-tiers]].

## Commands

```bash
brain-kit graphify . --promote
brain-kit graph search "source capture" --root .
brain-kit graph neighbors "llm wiki" --root .
```

## Related

- [[llm-wiki]]
- [[source-capture]]
