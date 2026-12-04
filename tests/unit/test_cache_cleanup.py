"""NFR-7 retention with the MCP server closed and without persistent caching."""

import sqlite3
import time
from contextlib import closing

from yt_mcp.cache_cleanup import prune_cache
from yt_mcp.config import Settings
from yt_mcp.context import build_context
from yt_mcp.services.discovery import get_video_details
from yt_mcp.storage import Storage

DAY = 86_400


def test_standalone_cleanup_preserves_fresh_cache_and_other_state(tmp_path):
    path = tmp_path / "state.sqlite3"
    storage = Storage(path)
    now = time.time()
    for key, fetched, expires in (
        ("old", now - 29 * DAY, now + DAY),
        ("expired", now - DAY, now - 60),
        ("fresh", now, now + DAY),
    ):
        storage.execute(
            "INSERT INTO cache_entries VALUES (?, 'search', '[]', ?, ?)", (key, fetched, expires)
        )
    storage.execute("INSERT INTO quota_flags VALUES ('today', 'replay', 1)")
    storage.execute(
        "INSERT INTO proposals (proposal_id, content_json, content_hash, status, "
        "created_at, expires_at, updated_at) VALUES ('id', '{}', 'hash', 'proposed', ?, ?, ?)",
        (now, now + 30, now),
    )
    storage.close()

    assert prune_cache(path) == 2
    assert prune_cache(path) == 0
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT cache_key FROM cache_entries").fetchall() == [("fresh",)]
        assert db.execute("SELECT COUNT(*) FROM quota_flags").fetchone() == (1,)
        assert db.execute("SELECT COUNT(*) FROM proposals").fetchone() == (1,)


def test_cleanup_does_not_create_database(tmp_path):
    path = tmp_path / "missing.sqlite3"
    assert prune_cache(path) == 0
    assert not path.exists()


def test_memory_cache_keeps_hits_only_for_lifetime_of_server(tmp_path):
    settings = Settings(mode="replay", data_dir=tmp_path, cache_in_memory=True)
    persisted = Storage(settings.db_path)
    persisted.cache_put("legacy", "search", [], DAY)
    persisted.close()

    ctx = build_context(settings)
    try:
        get_video_details(ctx, "pyBasics001")
        used = ctx.ledger.used()
        get_video_details(ctx, "pyBasics001")
        assert ctx.provider.hits == 1
        assert ctx.ledger.used() == used
        assert ctx.storage.cache_stats() == {}
    finally:
        ctx.close()

    reopened = build_context(settings)
    try:
        assert reopened.provider.storage.cache_stats() == {}
        assert reopened.ledger.used() == used
    finally:
        reopened.close()
