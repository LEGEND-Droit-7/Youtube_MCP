---
title: FR-2 Similar channels
type: requirement
status: active
created: 2026-11-25
updated: 2026-11-25
tags: [requirement, fr]
---
# FR-2: Similar channels

**SRS v1.4 summary:** Accept channel URLs/IDs/handles; compare descriptions and recent-video metadata; ranked list with reasons; work when statistics are hidden.

**MCP tool(s):** `find_similar_channels`

**Evidence notes:** [[no-related-videos-endpoint]], [[tfidf-cosine-similarity]]

**Traceability:** see `docs/traceability.md` and [[requirements-map]].

## Replay verification

The public discovery smoke check resolved a synthetic channel handle and
returned ranked channels. For a legacy custom URL, supply the channel
handle or channel ID. See [[tfidf-cosine-similarity]].
