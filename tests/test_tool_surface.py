"""The 0.4 MCP list, and the two merged tools that need a browser."""

from __future__ import annotations

import asyncio
import logging

import pytest

from browser_director.mcp import BrowserServer

CANONICAL = {
    "navigate",
    "click",
    "fill",
    "type",
    "select",
    "hover",
    "focus",
    "press",
    "upload",
    "wait",
    "screenshot",
    "read",
    "evaluate",
    "assert",
    "scroll",
    "viewport",
    "inspect",
    "clear_storage",
    "dialog",
    "page",
    "find",
    "browser_status",
    "get_agent_guide",
    "suggest_next_actions",
    "spotlight",
    "mock",
    "generate_voiceover",
    "media_duration",
    "recording",
    "annotate",
    "camera",
    "render_demo",
    "check_environment",
    "stock_music",
    "presentation",
}


def _names(server: BrowserServer) -> set[str]:
    listed = asyncio.run(server.server.list_tools())
    return {tool.name for tool in listed}


def test_default_list_is_the_canonical_35(monkeypatch):
    monkeypatch.delenv("BROWSER_DIRECTOR_LEGACY_TOOLS", raising=False)
    names = _names(BrowserServer("surface"))
    assert names == CANONICAL
    assert len(names) == 35
    assert "wait_for" not in names
    assert "goto" not in names


def test_legacy_flag_registers_aliases_once(monkeypatch, caplog):
    monkeypatch.setenv("BROWSER_DIRECTOR_LEGACY_TOOLS", "1")
    import browser_director.surface as surface

    surface._LEGACY_WARNED = False
    with caplog.at_level(logging.WARNING, logger="browser_director.surface"):
        server = BrowserServer("legacy")
    listed = asyncio.run(server.server.list_tools())
    by_name = {tool.name: tool for tool in listed}
    assert len(by_name) == 84
    assert CANONICAL <= set(by_name)
    description = by_name["wait_for"].description
    assert description.startswith("Deprecated. Use wait until=selector instead.")
    assert by_name["goto"].description.startswith("Deprecated. Use navigate action=goto instead.")
    warnings = [record.message for record in caplog.records if "BROWSER_DIRECTOR_LEGACY_TOOLS" in record.message]
    assert len(warnings) == 1


@pytest.mark.asyncio
async def test_click_index_and_wait_until_text(fresh_page):
    server = fresh_page
    await server.evaluate(
        """
        document.body.innerHTML = `
            <button class="item" id="one">one</button>
            <button class="item" id="two">two</button>
            <p id="status">waiting</p>
        `;
        document.getElementById('two').addEventListener('click', () => {
            document.getElementById('status').textContent = 'Results loaded';
        });
        """
    )
    tools = server.server._tool_manager
    clicked = await tools.get_tool("click").fn(".item", index=1)
    assert clicked["success"] is True
    waited = await tools.get_tool("wait").fn(until="text", text="Results loaded", timeout_ms=2000)
    assert waited["success"] is True
    read = await tools.get_tool("read").fn("#status", part="text")
    assert read["data"]["text"] == "Results loaded"
