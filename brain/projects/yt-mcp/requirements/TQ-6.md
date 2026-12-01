---
title: TQ-6 Over-budget rejection
type: requirement
status: active
created: 2026-11-25
updated: 2026-11-25
tags: [requirement, tq]
---
# TQ-6: Over-budget rejection

**SRS v1.4 summary:** Prove an over-budget workflow is rejected before any API call.

**Evidence notes:** [[youtube-api-quota]]

**Traceability:** see `docs/traceability.md` and [[requirements-map]].

## Offline verification

The [quota preflight tests](../../../../tests/e2e/test_quota_preflight.py)
verify that over-budget workflows are rejected before a provider call.
