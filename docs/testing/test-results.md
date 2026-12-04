# Test results

The dated runs below are prior project-checkout evidence. Their original run dates are preserved.

## Run of 25 Nov 2026 (local, before first push)

Environment: macOS (Darwin 24.1), Python 3.12.4, `mcp` 2.3.0, replay mode, no network.

| Suite | Command | Result |
|---|---|---|
| Unit (TQ-1, TQ-8) | `pytest tests/unit` | **93 passed** |
| Integration (TQ-2) | `pytest tests/integration` | **28 passed** |
| End-to-end + negative + over-budget (TQ-3, TQ-4, TQ-6) | `pytest tests/e2e` | **55 passed** |
| Security (SRS 5.4) | `pytest tests/security` | **35 passed** |
| **Total** | `pytest` | **211 passed**, 3 live tests deselected |
| Live (TQ-5) | `pytest -m live tests/live` | 3 skipped (no `YT_MCP_API_KEY` locally) - **to run** |
| Coverage | `pytest --cov=yt_mcp` | **92 %** of 2,069 statements |
| Lint / format | `ruff check`, `ruff format --check` | pass / 67 files formatted |
| Skill validation | `python scripts/validate_skills.py` | 5 skills OK |
| Brain validation | `python scripts/validate_brain.py` | 50 notes + 7 ADR citations OK |
| Skill evaluations (TQ-7) | `python scripts/run_skill_evals.py` | **18/18 passed** (see `skill-eval-results.md`) |
| local-check (SK-2) | `python skills/local-check/scripts/local_check.py` | build, tests, start_server (9 tools, 2 resources), read_only_call: PASS |
| Secret scan | `python scripts/scan_secrets.py` | 0 findings |

## CI runs

| Date | Commit / tag | CI run | Result | Notes |
|---|---|---|---|---|
| 2026-12-01 | `868d704` (C3 merge) | [run 46697164428](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/46697164428) | 10/10 checks passed | Release tags are applied by the team on `main` after acceptance (see Stage 4 review) |

## Live smoke test

Run with a real API key and OAuth client before the demo:

| Date | Test | Units used | Result | Notes |
|---|---|---|---|---|
| 2026-11-25 | `pytest -m live tests/live` | <= 20 | 3 passed | first contact with the real API |
| 2026-11-25 | `scripts/run_full_demo.sh`: OAuth in browser, FR-1..FR-5 live, private 17-video playlist created, retry -> `already_created` | ~940 (incl. 17 inserts) | pass | found DEF-005 (link noise), fixed and re-verified live |

## GitHub live API verification

- 2026-12-04, main at `3233d59`, manual GitHub Actions dispatch. All three live smoke tests passed in 0.86 seconds, including the quota-budget check. The configured limits were 20 units and two search calls. [Run](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/47383701646)
- The first automatic scheduled run remains pending.

## C3 verification on the new checkout

- Offline pytest: **243 passed, 3 live tests deselected**.

- [C3 GitHub Actions run](https://github.com/LEGEND-Droit-7/Youtube_MCP/actions/runs/46697164428) passed all 10 checks.
- Independent replay on merge commit `868d704` verified that an unconfirmed request was blocked, confirmation created one synthetic playlist, and a retry returned the same playlist ID with `already_created=True`.

## Independent audit on branch `feat/audit-fixes` (2 Dec 2026, macOS, Python 3.14, replay)

- Offline pytest: **248 passed**, 1 skipped (Windows DPAPI/DACL), 3 live deselected. Ruff, skill and vault validators, 18/18 skill evaluations, secret scan and `local-check` pass.
- A separate stdio probe (about 60 checks over a real subprocess) covered every tool, both resources, the confirmation gate, no-duplicate retry and the auth/no-channel cases.
- Live smoke (`pytest -m live tests/live`, 2026-12-02, run on this branch with the project API key): **3 passed**, within the 20-unit / 2-search budget. No OAuth write was performed.

Live OAuth acceptance (`scripts/demo.py --live`, 2026-12-02, user-approved): all 9 tools ran against the real API with a signed-in account. `create_playlist` without `confirmed` returned `CONFIRMATION_REQUIRED`; with `confirmed=true` it created one **private** playlist (2/2 videos), and a retry of the same proposal returned `already_created=true` with the same playlist ID (FR-5.6). The playlist is a test artefact and can be deleted in YouTube Studio.
