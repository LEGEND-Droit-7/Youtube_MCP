"""TQ-8: regression tests for significant defects (see docs/testing/defect-log.md)."""

from tests.conftest import FIXTURES, call_tool
from yt_mcp.services.discovery import _channel_query
from yt_mcp.validation import CHANNEL_ID_RE, VIDEO_ID_RE


def test_def001_channel_query_keeps_core_topic_words_from_title():
    """DEF-001: words in the channel title (e.g. 'python') were dropped from the FR-2 query,
    so 'Python Tutor Hub' was matched with a guitar channel."""
    q = _channel_query("Python Tutor Hub", "python programming tutorial", "Python lessons", [])
    assert "python" in q.split()


def test_def001_python_channel_not_matched_to_guitar(make_ctx):
    out = call_tool(make_ctx(), "find_similar_channels", {"channel": "@pythontutorhub"})
    assert "Strum Lab" not in [r["title"] for r in out["results"][:2]]


def test_def002_playlist_excludes_videos_matching_only_a_generic_term(make_ctx):
    """DEF-002: 'python beginners' admitted 'Guitar Strumming Patterns for Beginners'."""
    out = call_tool(
        make_ctx(), "propose_playlist", {"topic": "python beginners", "total_minutes": 90}
    )
    assert out["ok"]
    assert not [v for v in out["videos"] if v["video_id"].startswith(("gt", "ck"))]


def test_def003_all_fixture_ids_are_valid_youtube_ids():
    """DEF-003: a generated fixture had a 10-character video ID."""
    for item in FIXTURES["videos"]["items"]:
        assert VIDEO_ID_RE.match(item["id"]), item["id"]
    for item in FIXTURES["videos"]["search_only"]:
        assert VIDEO_ID_RE.match(item["id"]), item["id"]
    for item in FIXTURES["channels"]["items"]:
        assert CHANNEL_ID_RE.match(item["id"]), item["id"]


def test_def005_links_in_descriptions_are_not_topic_terms():
    """DEF-005 (found in the first live run): 'https', 'com', 'www', 'youtu' from links in
    real descriptions dominated similarity reasons and the FR-3 interest profile."""
    from yt_mcp.services.text import tokenize

    text = (
        "Learn Python decorators. Code: https://github.com/x/y Course: www.example.com/p "
        "Short: youtu.be/abc123 Follow @someone on Instagram, mail me@site.com, click the link"
    )
    tokens = tokenize(text)
    assert {"learn", "python", "decorators", "code", "course"} <= set(tokens)
    assert not {"https", "com", "www", "youtu", "github", "instagram", "click", "link"} & set(
        tokens
    )


def test_def006_proposal_reports_small_duration_shortfall(make_ctx):
    out = call_tool(
        make_ctx(), "propose_playlist", {"topic": "python beginners", "total_minutes": 60}
    )
    assert out["ok"]
    assert 54 <= out["total_minutes"] < 60
    assert any("shortfall" in entry for entry in out["unmet_constraints"])


def test_def007_explicit_language_variant_requires_matching_metadata():
    from yt_mcp.models import Video
    from yt_mcp.services.playlist import _language_matches

    video = Video(id="pyBasics001", title="Example", default_audio_language="pt-PT")
    assert _language_matches(video, "pt") is True
    assert _language_matches(video, "pt-BR") is False
    assert _language_matches(video, "pt-PT") is True
    video.default_audio_language = "pt"
    assert _language_matches(video, "pt-BR") is None


def test_def008_failed_playlist_source_is_visible_in_both_tools(make_ctx):
    from yt_mcp.errors import YtMcpError

    for tool in ("recommend_videos", "analyze_engagement"):
        fault = YtMcpError("FORBIDDEN", "playlist inaccessible")
        ctx = make_ctx(faults={"get_playlist_items": [fault, None]})
        result = call_tool(ctx, tool)
        assert result["ok"] and result["status"] == "ok"
        sources = (
            result["signal_sources"]
            if tool == "recommend_videos"
            else result["data_availability"]["sources"]
        )
        assert sources["liked_videos"]["sample_limit"] == 50
        assert sources["playlist_items"]["status"] == "partial"
        assert sources["playlist_items"]["count"] > 0
        assert sources["playlist_items"]["failed_playlists"][0]["error_code"] == "FORBIDDEN"


def test_def012_playlist_topic_is_sanitised_before_search(make_ctx):
    """DEF-012: propose_playlist sent the raw topic to search.list, so operators such as
    '-', '|', quotes or 'intitle:' reached the API (NFR-6, AGENTS rule 4)."""
    from yt_mcp.services import playlist

    ctx = make_ctx()
    seen: list[str] = []
    original = ctx.raw_provider.search_videos

    def spy(query, n, relevance_language=None):
        seen.append(query)
        return original(query, n, relevance_language)

    ctx.raw_provider.search_videos = spy
    playlist.propose_playlist(ctx, 'python -beginners "x" | intitle:foo', 60)
    assert seen and all(ch not in seen[0] for ch in '-"|:')


def test_def012_topic_without_searchable_words_is_rejected(make_ctx):
    out = call_tool(make_ctx(), "propose_playlist", {"topic": "the - of", "total_minutes": 60})
    assert not out["ok"] and out["error"]["code"] == "INVALID_INPUT"


def test_def013_malformed_client_secrets_is_config_error(tmp_path):
    from yt_mcp.auth.oauth import GoogleOAuth
    from yt_mcp.config import Settings
    from yt_mcp.errors import YtMcpError

    for text in ("{not json", "[]", '{"installed": []}'):
        secrets = tmp_path / "cs.json"
        secrets.write_text(text)
        auth = GoogleOAuth(Settings(mode="live", data_dir=tmp_path, client_secrets_file=secrets))
        try:
            auth.start("read")
        except YtMcpError as err:
            assert err.code == "CONFIG_ERROR"
        else:
            raise AssertionError("expected CONFIG_ERROR")


def test_def014_boolean_is_not_accepted_as_integer(make_ctx):
    out = call_tool(
        make_ctx(), "find_similar_videos", {"video": "pyBasics001", "max_results": True}
    )
    assert not out["ok"]


def test_def015_empty_search_query_is_explained(make_ctx, fixtures_copy):
    """DEF-015: a source with no searchable text silently returned zero results."""
    for item in fixtures_copy["videos"]["items"]:
        if item["id"] == "pyBasics001":
            item["snippet"].update(title="!!!", description="", tags=[])
    out = call_tool(
        make_ctx(fixtures=fixtures_copy), "find_similar_videos", {"video": "pyBasics001"}
    )
    assert out["ok"] and out["result_count"] == 0
    assert out["notes"] and "searchable" in out["notes"][0]
