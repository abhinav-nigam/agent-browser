"""End-to-end check that a real MCP client can talk to the server over stdio."""

from __future__ import annotations

import sys

import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


@pytest.mark.asyncio
async def test_stdio_client_lists_and_calls_tool():
    # Same entry point as the browser-director-mcp script. Invoked with -c so the
    # test does not depend on where pip placed the console script (Scripts/ on Windows).
    params = StdioServerParameters(
        command=sys.executable,
        args=["-c", "from browser_director.mcp import main; main()"],
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init = await session.initialize()
            assert init.server_info.name == "browser-director"
            assert init.server_info.version == "0.4.0"

            listed = await session.list_tools()
            names = [tool.name for tool in listed.tools]
            assert len(names) == 35
            assert "navigate" in names
            assert "goto" not in names
            assert "wait_for" not in names
            assert "type" in names
            assert "render_demo" in names
            assert "get_agent_guide" in names

            guide = next(tool for tool in listed.tools if tool.name == "get_agent_guide")
            assert guide.annotations is not None
            assert guide.annotations.read_only_hint is True
            assert guide.output_schema is not None

            evaluate = next(tool for tool in listed.tools if tool.name == "evaluate")
            assert evaluate.annotations is not None
            assert evaluate.annotations.read_only_hint is False
            assert evaluate.annotations.destructive_hint is True
            assert evaluate.annotations.open_world_hint is True

            result = await session.call_tool("get_agent_guide", {"section": "intro"})
            assert result.is_error is False
            structured = result.structured_content
            assert structured is not None
            assert structured["success"] is True
            assert "content" in structured["data"]
