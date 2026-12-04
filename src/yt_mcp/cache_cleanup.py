"""Purge persisted public cache rows independently of the MCP server (NFR-7)."""

from __future__ import annotations

import argparse
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from .config import MAX_CACHE_TTL_SECONDS
from .storage import delete_expired_cache

SCHEDULED_MAX_AGE = MAX_CACHE_TTL_SECONDS - 2 * 24 * 3600


def prune_cache(db_path: Path) -> int:
    """Delete expired rows and add a two-day buffer for the daily scheduler."""
    path = db_path.expanduser().resolve()
    if not path.exists():
        return 0
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=15)) as db, db:
        return delete_expired_cache(db, SCHEDULED_MAX_AGE, time.time())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="Path to the YT-MCP SQLite file")
    args = parser.parse_args()
    try:
        removed = prune_cache(args.db)
    except sqlite3.Error as error:
        parser.exit(1, f"Cache cleanup failed: {error}\n")
    print(f"Removed {removed} expired or aging public cache entries.")


if __name__ == "__main__":
    main()
