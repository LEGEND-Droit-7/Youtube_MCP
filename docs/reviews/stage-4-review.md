# Stage 4 review

[Requirements traceability](../traceability.md) connects the SRS to the merged implementation, test cases, skills, and brain notes.

## Evidence

- Kabir recorded 243 offline tests passed and three live tests deselected on C3. All 10 checks passed for [PR #12](https://github.com/LEGEND-Droit-7/Youtube_MCP/pull/12). [GitHub Actions run](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/46697164428)
- Independent replay on merge commit 868d704 verified confirmation gating and idempotent retry. All 18 automated skill evaluations passed, and the vault validator checked 54 notes and their ADR citations. [Test results](../testing/test-results.md) and [Skill evaluations](../testing/skill-eval-results.md)
- The earlier live acceptance run verified a private three-video playlist, same-playlist retry, and OAuth revocation with the local token cleared. [Live acceptance record](../../brain/projects/yt-mcp/live-acceptance.md)
- GitHub Actions switched the hosted macOS job to macos-15-intel after repeated runner allocation delays. The test commands and check name were retained. [Runner fix PR #10](https://github.com/LEGEND-Droit-7/Youtube_MCP/pull/10)

- The Stage 4 checkout passed 243 offline tests with three live tests deselected and all 18 automated skill evaluations. The local check built both distributions and exercised the MCP server over stdio. Ruff, vault validation, skill validation, and the repository secret scan passed.

The Windows retention follow-up (2026-12-04, local changes based on 682bbd5) passed all 18 automated skill evaluations and the full local-check. The check built the source distribution and wheel, passed 252 offline tests (3 live tests deselected), started stdio with 9 tools and 2 resources, and completed a read-only call. Brain-query and the scripted replay demonstration passed. The replay verified the confirmation gate and returned the same playlist on retry.

A Windows cleanup task was registered for the local default database and completed with exit status 0 on 2026-12-04. It runs independently of the server when its Windows account is signed in. The optional in-memory cache supports deployments that cannot rely on cleanup while offline.

- [x] Live API workflow configured and manually verified on main at 3233d59. The API-key check and all three smoke tests passed. [GitHub Actions run](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/47383701646)

- [x] Expected evidence documented for all six manual skill evaluations. [Evaluation record](../testing/skill-eval-results.md#manual-llm-in-the-loop-evaluations)

## Open checks

- [ ] Live AI-client demonstration. Expected evidence is listed below. Record the actual date, client, commit, tester, and outcome after the run.

  - FR-1 and FR-2: ranked similar videos and channels in the client, with explanations.
  - FR-3 and FR-4: authorised recommendations and engagement analysis, with available-source labels.
  - FR-5 and video-to-playlist: a natural-language request, metadata-only summary, and playlist preview before approval. Capture runtimes, constraints, shortfall and privacy. Record a separate decline with no write, explicit approval of a preview, the resulting private playlist and short analysis, and a retry returning the same playlist.
  - Engineering walkthrough: local-check, brain-query, and one linked example from brain note through ADR, implementation and regression test.
  - Before sharing screenshots or logs, omit credentials and personal account details. Record manual skill outcomes in [Skill evaluation results](../testing/skill-eval-results.md).
- [ ] Record the first automatic run triggered by the schedule. The manual workflow pass is recorded above.
- Release tags: none exist yet. Tag `main` (for example `v1.0.0`) only after the team accepts the release.
- Track the legacy custom-channel URL fallback, timeout, and operator guidance for uncertain writes as follow-up work.
- Record team acceptance and a release tag when those steps are performed.
