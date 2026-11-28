---
name: browser-director
description: Install and run browser-director, the MCP server that operates a website and directs a narrated demo (spotlight, camera zoom, voiceover, cursor) from one process. Use when an agent needs to control a browser, inspect a page, or record a product walkthrough.
---

# browser-director

Credit: Abhinav Nigam. Source: https://github.com/abhinav-nigam/browser-director

browser-director is one MCP server for two jobs: operate a site, then direct a narrated demo of it. The GitHub repository is [abhinav-nigam/browser-director](https://github.com/abhinav-nigam/browser-director).

## Install

```bash
pip install browser-director
playwright install chromium
```

Optional voiceover support:

```bash
pip install "browser-director[video]"
```

`ffmpeg` is required for `render_demo`. Set `OPENAI_API_KEY` or `ELEVENLABS_API_KEY` before `generate_voiceover`.

Do not install `ai-agent-browser` for new work. That name is a deprecated shim.

## Run

Stdio, which is what the configs below use:

```bash
browser-director-mcp --allow-private
```

`--allow-private` is only for localhost and other private addresses. Leave it off for public sites.

The same server is `browser-director mcp`. The old commands `agent-browser` and `agent-browser-mcp` still run and print a deprecation warning.

Streamable HTTP, bound to localhost and unauthenticated:

```bash
browser-director-mcp --transport streamable-http --host 127.0.0.1 --port 8000
```

## MCP configs

Copy a template from `templates/` or use these.

Claude Code:

```bash
claude mcp add browser-director -- browser-director-mcp --allow-private
```

Cursor (`.cursor/mcp.json`), Claude Desktop, and Gemini CLI (`~/.gemini/settings.json`) share this shape. See `templates/cursor.mcp.json` and `templates/gemini.settings.json`.

```json
{
  "mcpServers": {
    "browser-director": {
      "command": "browser-director-mcp",
      "args": ["--allow-private"]
    }
  }
}
```

Codex (`~/.codex/config.toml`), also in `templates/codex.config.toml`:

```toml
[mcp_servers.browser-director]
command = "browser-director-mcp"
args = ["--allow-private"]
```

## Direct a demo

1. `get_agent_guide` if you do not already know the selector syntax.
2. `navigate` with `action=goto`. Private hosts fail until the server was started with `--allow-private`.
3. `spotlight` the control (`style=ring` for a wide block, `style=focus` for a short row, `style=outline` for a debug border). Then `camera` with `action=zoom`. Do not move the cursor while zoomed.
4. `generate_voiceover` before recording so the timing is known. `media_duration` reads the length (needs `pip install 'browser-director[video]'`).
5. `recording` with `action=start`, perform the clicks, then `action=stop`.
6. `render_demo` with the recording, the voiceover, and optional music. It writes an MP4 and stops after 120 seconds. Longer Ken Burns, titles, and multi-clip edits are ffmpeg commands returned by `check_environment`, not extra tools.

`evaluate` runs arbitrary JavaScript in the page origin. Do not use it on a logged-in session you would not hand to the agent.

## Package this skill

From the repository:

```bash
cd skill && zip -r ../browser-director-skill.zip . -x '*.DS_Store'
```

The zip must contain `SKILL.md` at its root and stay under 50 MB. CI checks that layout.
