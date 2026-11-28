# browser-director 0.3.0

This draft describes the 0.3.0 release. In 0.4 the MCP names changed: `camera_zoom` is `camera` with `action=zoom`, and `get_audio_duration` is `media_duration`. The default list is 35 tools.

I shipped browser-director 0.3.0 to PyPI. It is the rename of the project that used to be installed as ai-agent-browser. The GitHub repository is abhinav-nigam/browser-director.

The server lets an agent operate a site: open a URL, click, type, and read the page. The same server can direct a narrated demo. `spotlight` marks an element, `camera_zoom` moves in, a virtual cursor follows the action, and `render_demo` muxes the recording with a voiceover. The clip on the README is the English Wikipedia article for the Model Context Protocol. The agent types the search, puts a ring spotlight on the opening paragraph, zooms in, then puts a focus spotlight on an infobox row. The voice is OpenAI tts-1-hd, voice nova, from `generate_voiceover`. The mp4 is 50 seconds at 1280×720. The gif is a 13.6 second highlight, not the whole take. `get_audio_duration` needs mutagen, which is in `pip install 'browser-director[video]'`. The recipe falls back to espeak-ng when `OPENAI_API_KEY` is unset. The published clip did not use that fallback.

I looked at the current docs for the two projects people will compare this with. Playwright MCP records video (`browser_start_video`, `browser_stop_video`), adds chapter cards, and can annotate the next action with a callout. Vercel’s agent-browser is a Rust CLI with an MCP mode (`agent-browser mcp`). Its recording notes describe `record start` / `record stop` and a `--cursor` overlay. I did not find spotlight, camera zoom, or voiceover there. I am not claiming those projects will never add them. I am saying they are not what I found documented when I wrote this.

`uvx browser-director mcp` is the command in the Claude Desktop, Cursor, and Claude Code snippets. I ran that command against the 0.3.0 release. It answered an MCP initialize and listed 71 tools.

The old command names still run and print a warning. `pip install ai-agent-browser` installs a shim that depends on browser-director 0.3.0 and warns on import.

The GitHub repository is abhinav-nigam/browser-director. browser-director 0.3.0 is on PyPI. The MCP registry listing is io.github.abhinav-nigam/browser-director.
