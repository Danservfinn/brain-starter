---
type: concept
status: active
updated: {{today}}
created: {{today}}
sources: 0
tags: [starter, sources, capture]
---

# Source Capture

[[source-capture]] keeps raw evidence separate from synthesized wiki pages.

## Workflow

1. Put the original file under `raw/`, `raw/sources/`, or register it from its current path.
2. Add it to `raw/.manifest.json` with `brain-kit raw add --privacy-tier private`.
3. Synthesize conclusions into pages like [[example-project]] or [[llm-wiki]].
4. Link the resulting pages from [[index]].

## Manifest

The manifest uses `brain-source-capture-manifest/v1` fields for source id, source type, privacy tier, raw artifacts, touched pages, added links, timestamps, and verification.

## Related

- [[generated-graph]]
- [[privacy-tiers]]
