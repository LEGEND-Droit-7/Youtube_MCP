# YT-MCP testing

This is the Stage 3 testing deliverable. The linked records contain the full test plan,
executable test cases, execution results, and skill evaluations.

| Evidence | Location |
|---|---|
| Scope, fixtures, test levels, and CI plan | [Test and CI plan](testing/test-plan.md) |
| Unit and integration cases | [Unit tests](../tests/unit), [integration tests](../tests/integration) |
| System cases for FR-1 through FR-5 through MCP | [Tool tests](../tests/e2e/test_tools_e2e.py), [playlist confirmation and recovery](../tests/e2e/test_playlist_gate.py) |
| Negative, quota and security cases | [Negative tests](../tests/e2e/test_negative.py), [quota tests](../tests/e2e/test_quota_preflight.py), [security tests](../tests/security) |
| Local and GitHub execution evidence | [Test results](testing/test-results.md) |
| Automated and manual skill evaluations | [Skill evaluation results](testing/skill-eval-results.md) |
| Product-specific evaluation cases | [video-to-playlist](../skills/video-to-playlist/SKILL.md), [evaluation cases](../skills/video-to-playlist/evals/evals.json) |
| Defects and regression coverage | [Defect records](defects.md) |

Run the offline suite from the repository root with `python -m pytest -q`. It uses
synthetic fixtures and mocked services. Live smoke tests run separately.

## System acceptance cases

| Requirement | Case exercised through MCP |
|---|---|
| FR-1 | Rank similar videos and explain the ranking, including a source with missing tags. |
| FR-2 | Rank similar channels, including a source with hidden subscriber statistics. |
| FR-3 | Generate recommendations from the authorised account's available signals. |
| FR-4 | Report engagement summaries, trends, period comparisons and data availability. |
| FR-5 | Preview constrained playlists, reject writes before confirmation, create the approved private playlist, and resume or retry without a duplicate. |

## Verified results

- Windows offline run on 4 December 2026 passed 252 tests with three live tests deselected.
- All 18 automated skill evaluations passed. The manual evaluation record includes the
  separately reported client results.
- The manually dispatched GitHub live smoke run on main at 3233d59 passed all three tests,
  including the quota-budget check. [GitHub Actions run](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/47383701646)
