---
title: macOS hosted runner queue incident
type: project
status: active
created: 2026-12-01
updated: 2026-12-01
tags: [ci, macos, runner, testing]
requirements: [TQ-5]
ai_assisted: true
---

# macOS hosted runner queue incident

## What we observed

During PR #9, nine CI jobs passed while the macOS job repeatedly waited for
a GitHub-hosted runner. The job condition evaluated to true, and GitHub
announced a runner more than once, but the job API still showed zero
started steps. A targeted retry preserved the other nine passes and also
stayed queued. There was no macOS pytest result from those attempts.

## What changed

Commit 9c3f4d0 routed the macOS matrix entry to the GitHub-hosted
macos-15-intel image. It retained the existing check name, Python 3.12 and
test commands. Linux and Windows kept their existing runner labels.
The change was limited to CI configuration.

The replacement job ran on macOS 15 with Intel x64. The earlier macos-latest
label targeted an Arm64 image, so this passing job demonstrates hosted macOS
coverage on Intel. It does not establish an Arm64 test result for this run.
The visible check name stayed the same. Read the requested runner label
when identifying the actual environment.

## Result and response for next time

The replacement macOS job executed pytest and passed. All ten jobs in
the fresh CI run succeeded. A queued job with no steps is a runner-start
problem. Check the job state and logs before debugging application code.
Try a targeted retry first. If it repeatedly stalls, consider a supported
alternate hosted image while preserving the checks, and record which
environment actually passed.

- [Original queued attempt](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/46513096991/job/142212269816)
- [Passing hosted macOS job](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/46523211898/job/142217259999)
- [Full passing CI run](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/46523211898)
- [GitHub runner image labels](https://github.com/actions/runner-images)

Related requirement: [[TQ-5]].
