# browser-director 0.3.0

I shipped browser-director 0.3.0 to PyPI. It is the rename of the project that used to be installed as ai-agent-browser. The GitHub repository is still called agent-browser. I have not renamed it, and I have not submitted the MCP registry entry.

The server lets an agent operate a site: open a URL, click, type, and read the page. The same server can direct a narrated demo. `spotlight` marks an element, `camera_zoom` moves in, a virtual cursor follows the action, and `render_demo` muxes the recording with a voiceover. `generate_voiceover` calls OpenAI or ElevenLabs when a key is set. The clip on the README does not use either key. I generated the narration with espeak-ng and passed that wav to `render_demo`.

I looked at the current docs for the two projects people will compare this with. Playwright MCP records video (`browser_start_video`, `browser_stop_video`), adds chapter cards, and can annotate the next action with a callout. Vercel’s agent-browser is a Rust CLI with an MCP mode (`agent-browser mcp`). Its recording notes describe `record start` / `record stop` and a `--cursor` overlay. I did not find spotlight, camera zoom, or voiceover there. I am not claiming those projects will never add them. I am saying they are not what I found documented when I wrote this.

`uvx browser-director mcp` is the command in the Claude Desktop, Cursor, and Claude Code snippets. I ran that command against the 0.3.0 release. It answered an MCP initialize and listed 71 tools.

The old command names still run and print a warning. `pip install ai-agent-browser` installs a shim that depends on browser-director 0.3.0 and warns on import.

What is still open: the registry submission, the repository rename, and a voiceover that is not espeak-ng. The README says so.
