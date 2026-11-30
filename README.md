# YouTube MCP

An MCP server for YouTube video and channel discovery, personalised recommendations, engagement analysis, and confirmation-gated playlist creation.

## Local setup

Use Python 3.11 or later in a virtual environment.

```sh
python -m pip install -e ".[dev]"
YT_MCP_MODE=replay python -m yt_mcp
```bash
cat >> brain/resources/mcp-stdio-tools-resources.md <<'EOF'

## Replay integration check

The stdio smoke check discovered nine tools with structured output schemas
and two skill resources. A get_video_details call returned the expected
synthetic video in replay mode.
