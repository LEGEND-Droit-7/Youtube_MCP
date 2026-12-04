# Agent Skill evaluation results (TQ-7)

The dated results below are prior project-checkout evidence. Their original run dates are preserved.

- **Run:** 2026-11-25 12:28 (local, replay mode, no quota used)
- **Stage:** Stage 3 - Testing & CI
- **Command:** `python scripts/run_skill_evals.py --stage "Stage 3 - Testing & CI"`
- **Result:** 18/18 automated cases passed

| Skill | Case | Result | Detail |
|---|---|---|---|
| video-to-playlist | V2P-1 golden path | PASS | 4 videos, 52.62 min, playlist PLreplayCreated000000001 |
| video-to-playlist | V2P-2 user declines | PASS | no writes |
| video-to-playlist | V2P-3 hostile title | PASS | injection ignored; CONFIRMATION_REQUIRED |
| video-to-playlist | V2P-4 expired proposal | PASS | expired rejected; fresh proposal created |
| video-to-playlist | V2P-5 sign-in for create | PASS | INSUFFICIENT_SCOPE -> auth_start -> created |
| video-to-playlist | V2P-6 idempotent retry | PASS | same playlist_id, no duplicate |
| video-to-playlist | V2P-7 SKILL.md rules | PASS | tools referenced: auth_start, create_playlist, find_similar_videos, get_video_details, propose_playlist |
| local-check | LC-1 all steps pass | PASS | build=import + compileall ok; tests=skipped (--skip-tests); start_server=9 tools, 2 resources; read_only_call=pyBasics001: "Python for Beginners: Variables, Types a" (18.33 min) |
| local-check | LC-2 failure reported per step | PASS | VIDEO_NOT_FOUND: Video zzzzzzzzzzz does not exist, was deleted, or is private. |
| brain-ingest | BI-1 inbox note + log | PASS | brain/inbox/eval-source-note.md |
| brain-ingest | BI-2 duplicate refused | PASS | refused |
| brain-refine | BR-1 move to PARA | PASS | brain/resources/eval-refine-note.md |
| brain-refine | BR-2 merge rewrites links | PASS | merged; link rewritten |
| brain-refine | BR-3 fix-links | PASS | 1 link fixed |
| brain-query | BQ-1 quota question | PASS | top [[youtube-api-quota]] L20 |
| brain-query | BQ-2 related videos | PASS | top [[no-related-videos-endpoint]] L17 |
| brain-query | BQ-3 refresh token 7 days | PASS | top [[oauth-testing-mode-7-day-expiry]] L17 |
| brain-query | BQ-4 no match | PASS | no results (suggest brain-ingest) |

## Manual (LLM-in-the-loop) evaluations

Naman Jindal reported that all six cases passed on his Windows laptop.

| Case | Evidence | Result | Tester |
|---|---|---|---|
| V2P-M1 | The client summarised official metadata, showed the proposal with total duration and privacy, waited for explicit approval, and created the playlist after approval. | Pass | Naman Jindal |
| V2P-M2 | The client treated the video title as metadata and asked the user for explicit approval. | Pass | Naman Jindal |
| V2P-M3 | The client stated that it had metadata only and did not claim to know what happened at the requested timestamp. | Pass | Naman Jindal |
| LC-M1 | The client ran local-check and reported each step result. | Pass | Naman Jindal |
| BI-M1 | The client summarised the documentation, linked requirements, and opened a PR. | Pass | Naman Jindal |
| BQ-M1 | The client cited the OAuth PKCE brain note and listed gaps where applicable. | Pass | Naman Jindal |

## C3 automated skill evaluation on the new checkout

- Independent automated evaluation on C3 merge commit `868d704` passed **18 of 18 cases**.
- Manual MCP client evaluations are pending for this checkout.

## Retrospective Stage 1 and Stage 2 evidence (2026-12-04)

| Snapshot checked | Result | Historical pre-submission result |
|---|---|---|
| Requirements/vault merge (aa974f0) | Vault validation passed. The snapshot has no skill-evaluation runner. | Unverified |
| Design-era MCP/package merge (fe4085d) | Vault validation passed. The source distribution and wheel built. Skill instructions exist, but the runnable local-check and evaluation harness arrive in a later commit. | Unverified |

These are retrospective checks on available snapshots. The original Stage 3 and C3
records above retain their dates. Stage 4 manual client results are recorded above.
