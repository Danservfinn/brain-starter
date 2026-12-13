---
type: analysis
status: active
updated: {{today}}
created: {{today}}
sources: 0
tags: [starter, audit, brain]
---

# Starter Audit

## Question

Is the new [[llm-wiki]] initialized and ready for first real sources?

## Findings

- The operating pages [[home]], [[hot]], [[todo]], [[log]], and [[index]] exist.
- Starter pages link [[example-entity]], [[example-project]], [[local-tooling]], [[source-capture]], [[generated-graph]], and [[privacy-tiers]].
- Run `brain-kit doctor .` to validate structure.
- Run `brain-kit graphify . --promote` to create first generated graph artifacts.

## Recommendation

Replace starter pages with real context after capturing the first source.

## Related

- [[home]]
- [[index]]
