"""render_demo guards, legacy command warnings, the shim, and the README tool count."""

from __future__ import annotations

import asyncio
import importlib.util
import sys
from pathlib import Path

import pytest

from browser_director.legacy import warn_if_legacy_command
from browser_director.mcp import BrowserServer

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_legacy_mcp_command_warns(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["agent-browser-mcp"])
    warn_if_legacy_command()
    err = capsys.readouterr().err
    assert "deprecated" in err
    assert "browser-director-mcp" in err


def test_current_command_is_quiet(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["browser-director-mcp"])
    warn_if_legacy_command()
    assert capsys.readouterr().err == ""


@pytest.mark.asyncio
async def test_render_demo_rejects_missing_video_and_escape(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    server = BrowserServer("render-test")
    missing = await server.render_demo(video="missing.webm", output="out.mp4")
    assert missing["success"] is False
    assert "not found" in missing["message"]

    escaped = await server.render_demo(video="../outside.webm", output="out.mp4")
    assert escaped["success"] is False
    assert "escapes" in escaped["message"].lower() or "working directory" in escaped["message"].lower()


def test_readme_tool_count_matches_registered_tools(monkeypatch):
    monkeypatch.delenv("BROWSER_DIRECTOR_LEGACY_TOOLS", raising=False)
    server = BrowserServer("count")
    registered = asyncio.run(server.server.list_tools())
    readme = (REPO_ROOT / "README.md").read_text()
    marker = "<!-- tool-count: "
    assert marker in readme
    count = int(readme.split(marker, 1)[1].split(" ", 1)[0])
    assert count == len(registered)
    assert f"**{count} tools**" in readme


def test_compat_shim_warns_and_reexports(capsys):
    shim = REPO_ROOT / "compat" / "ai-agent-browser" / "src" / "agent_browser" / "__init__.py"
    spec = importlib.util.spec_from_file_location("agent_browser_shim", shim)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with pytest.warns(DeprecationWarning, match="browser-director"):
        spec.loader.exec_module(module)
    err = capsys.readouterr().err
    assert "deprecated" in err
    assert module.BrowserDriver is not None
    assert module.__version__ == "0.4.0"
