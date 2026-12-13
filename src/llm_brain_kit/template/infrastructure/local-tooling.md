---
type: infrastructure
status: active
updated: {{today}}
created: {{today}}
sources: 0
tags: [starter, cli, obsidian]
---

# Local Tooling

[[llm-wiki]] maintenance is driven by `brain-kit`, Obsidian, Git, and local shell commands.

## Provides

- Vault initialization and schema validation.
- Raw source registration for [[source-capture]].
- Generated graph artifacts for [[generated-graph]].
- Local-first guardrails for [[privacy-tiers]].

## Commands

```bash
brain-kit doctor .
brain-kit index . --write
brain-kit graphify . --promote
```

## Related

- [[example-project]]
- [[source-capture]]
