# YT-MCP: YouTube Video Intelligence MCP Server

A local **stdio MCP server** that lets an MCP-compatible AI client (Claude, ChatGPT, Gemini...)
find similar videos and channels, recommend and analyse from your account signals, and build
constraint-based playlists **only after you explicitly confirm**. It uses the **official YouTube
Data API v3 only** (no scraping, no unofficial endpoints). Requirements: SRS v1.4.

| Tool | Purpose | Auth |
|---|---|---|
| `get_video_details` | Public metadata for one video | API key or sign-in |
| `find_similar_videos` | FR-1 ranked similar videos, with reasons | public |
| `find_similar_channels` | FR-2 ranked similar channels | public |
| `recommend_videos` | FR-3 recommendations from likes, subscriptions, playlists | OAuth |
| `analyze_engagement` | FR-4 analysis of the same signals | OAuth |
| `propose_playlist` | FR-5 build and preview a playlist (writes nothing) | public |
| `create_playlist` | FR-5 create the approved proposal (the only write) | OAuth, write scope |
| `auth_start` | Google sign-in / sign-out | user consent |
| `get_server_status` | Mode, sign-in state, quota estimate | none |

Resources: `skill://video-to-playlist` and `skill://local-check`. Scores are
**application-computed**, not YouTube metrics. "Analysis" uses likes, subscriptions and
playlists; the API exposes **no watch history**, and nothing here claims otherwise.

## Quick start (replay mode: synthetic fixtures, no network, no quota)

Python 3.11+ in a virtual environment:

```sh
python -m pip install -e ".[dev]"
python scripts/demo.py            # narrated FR-1..FR-5 demo over real stdio
python -m yt_mcp                  # start the server (replay is the default mode)
```

Register it with an MCP client, for example Claude Code:

```sh
claude mcp add yt-mcp -- python -m yt_mcp
```

or in a client config file (Claude Desktop):

```json
{ "mcpServers": { "yt-mcp": { "command": "python", "args": ["-m", "yt_mcp"] } } }
```

## Live mode (real YouTube data; spends quota)

1. In Google Cloud, enable **YouTube Data API v3** and create an **API key** (restrict it to that
   API). For personal tools also create an **OAuth client of type Desktop app** and download its
   JSON. Keep both **outside the repository**.
2. Provide settings through the MCP client's `env` block or a private file at `~/.yt-mcp/env`
   (lines like `export YT_MCP_API_KEY="..."`). Never commit real values.
3. Sign in once with the `auth_start` tool (`scopes="read"` for recommendations/analysis,
   `"read_write"` to create playlists) or `python scripts/oauth_login.py`. While your OAuth app is
   in *Testing* mode Google expires refresh tokens after 7 days; call `auth_start` again.

```sh
YT_MCP_MODE=live YT_MCP_API_KEY=... YT_MCP_CLIENT_SECRETS=/path/client_secret.json python -m yt_mcp
```

| Variable | Default | Meaning |
|---|---|---|
| `YT_MCP_MODE` | `replay` | `replay` (fixtures) or `live` |
| `YT_MCP_API_KEY` | - | YouTube Data API key for public reads |
| `YT_MCP_CLIENT_SECRETS` | - | path to the OAuth Desktop client JSON |
| `YT_MCP_DATA_DIR` | `~/.yt-mcp` | cache, quota ledger, proposals, token file |
| `YT_MCP_DAILY_UNIT_LIMIT` / `YT_MCP_DAILY_SEARCH_LIMIT` | 10000 / 100 | quota budgets |
| `YT_MCP_QUOTA_RESERVE_UNITS` | 200 | units never planned for |
| `YT_MCP_HTTP_TIMEOUT` / `YT_MCP_HTTP_RETRIES` | 10 / 2 | capped at 10 s and 2 retries |
| `YT_MCP_CACHE_TTL_{VIDEO,CHANNEL,SEARCH,UPLOADS}` | see `config.py` | seconds, capped at 30 days |
| `YT_MCP_PROPOSAL_TTL` | 1800 | seconds a proposal stays confirmable |
| `YT_MCP_REPLAY_AUTH` | `granted` | replay account: `granted`, `readonly`, `none`, `no_channel` |

Logs go to **stderr** (secrets redacted); stdout is reserved for the MCP stream.

## Tool examples

Arguments are JSON; every result is `{"ok": true, ...}` or `{"ok": false, "error": {...}}`.

```text
get_video_details      {"video": "https://youtu.be/pyBasics001"}
find_similar_videos    {"video": "pyBasics001", "max_results": 5}
find_similar_channels  {"channel": "@pythontutorhub"}
recommend_videos       {"max_results": 5}
analyze_engagement     {"period_days": 90}
propose_playlist       {"topic": "python", "total_minutes": 120, "max_video_minutes": 20}
create_playlist        {"proposal_id": "<from propose>", "proposal_hash": "<from propose>", "confirmed": true}
auth_start             {"scopes": "read_write"}   |   {"revoke": true}
get_server_status      {}
```

The playlist flow: `propose_playlist` returns a preview (videos, runtimes, total, language
coverage, privacy, unmet constraints, `proposal_id`, `proposal_hash`). Show it to the user and call
`create_playlist` with `confirmed=true` **only after** they approve. An absent, expired or changed
proposal is rejected; retrying the same proposal never creates a second playlist; partial
failures are reported and resumed in the same playlist. Playlists default to private.

## Error format

```json
{ "ok": false, "error": { "code": "QUOTA_BUDGET_EXCEEDED", "message": "...", "next_action": "..." } }
```

`isError` is also set on the MCP result. Codes include `INVALID_INPUT`, `INVALID_VIDEO_REFERENCE`,
`INVALID_CHANNEL_REFERENCE`, `VIDEO_NOT_FOUND`, `CHANNEL_NOT_FOUND`, `AUTH_REQUIRED`,
`AUTH_EXPIRED`, `INSUFFICIENT_SCOPE`, `NO_CHANNEL`, `QUOTA_BUDGET_EXCEEDED`, `QUOTA_EXCEEDED`,
`RATE_LIMITED`, `CONFIRMATION_REQUIRED`, `PROPOSAL_*`. Full schemas and the complete list:
[docs/tool-reference.md](docs/tool-reference.md).

## Local cache retention

The server deletes expired public metadata while running and at startup. For a persistent
cache, run the same cleanup independently of the server. The standalone command deletes
expired entries and entries aged 28 days or more, leaving room for a missed daily run.
Use the SQLite path for the MCP client's configured data directory.

On Windows, register the daily and at-logon task from the repository root. Supply the
full path to the Python interpreter you use for YT-MCP if your shell resolves a Store alias.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/register_cache_cleanup.ps1 -DatabasePath "$env:USERPROFILE/.yt-mcp/yt_mcp.sqlite3"
Start-ScheduledTask -TaskName "YT-MCP Public Cache Cleanup"
Get-ScheduledTaskInfo -TaskName "YT-MCP Public Cache Cleanup"
```

Keep this checkout available to the task. On macOS or Linux, use your OS scheduler to run
`python -m yt_mcp.cache_cleanup --db /absolute/path/to/yt_mcp.sqlite3` daily from an
environment with YT-MCP installed, with catch-up after downtime. A stopped machine or
unavailable task account cannot enforce disk deletion while offline.

Set `YT_MCP_CACHE_IN_MEMORY=1` in the MCP client's environment if the cache must leave no
persisted metadata rows during downtime. At startup this clears old metadata cache rows
and uses a process-local cache. Cache hits within the process still avoid quota use.
The SQLite quota ledger and playlist proposal state remain persistent.

## Develop and verify

```sh
pytest                                      # offline tests (fixtures only)
ruff check src tests scripts skills && ruff format --check src tests scripts skills
python scripts/validate_skills.py && python scripts/validate_brain.py
python scripts/run_skill_evals.py --no-write
python skills/local-check/scripts/local_check.py   # build, test, start server, one read-only call
```

Never run `pytest -m live` unless you intend to spend quota (a scheduled workflow does this with
a fixed budget).

## Documentation map

[AGENTS.md](AGENTS.md) (rules for AI agents) - [CONTRIBUTING.md](CONTRIBUTING.md) (branching, PRs) -
[docs/design/architecture.md](docs/design/architecture.md) (UML/ER) - [docs/adr/](docs/adr/) -
[docs/traceability.md](docs/traceability.md) - [docs/testing/](docs/testing/) -
[docs/tool-reference.md](docs/tool-reference.md) - [skills/](skills/) - [brain/index.md](brain/index.md)
(second brain) - [CHANGELOG.md](CHANGELOG.md)
