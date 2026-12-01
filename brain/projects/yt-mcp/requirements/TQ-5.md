---
title: TQ-5 Fixtures in CI, scheduled live tests
type: requirement
status: active
created: 2026-11-25
updated: 2026-11-25
tags: [requirement, tq]
---
# TQ-5: Fixtures in CI, scheduled live tests

**SRS v1.4 summary:** CI uses fixtures/mocks; scheduled live tests with fixed quota budget.

**Evidence notes:** [[youtube-api-quota]]

**Traceability:** see `docs/traceability.md` and [[requirements-map]].

## Offline CI rollout

C2 adds replay-mode CI with synthetic fixtures. The scheduled live workflow
is a separate step. Record the GitHub Actions result after reviewing the run.

**Hosted CI evidence:** [[macos-ci-runner-incident]] records the queued macOS attempts and the successful alternate hosted run.

## Live verification evidence

See [[youtube-live-setup-windows]] for setup and [[live-acceptance]]
for the earlier manual run. Scheduled CI results are recorded separately.
