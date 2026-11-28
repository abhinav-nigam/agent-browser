# X thread draft

First person, for Abhinav Nigam. Not posted.

1. I published browser-director 0.3.0 on PyPI. It is an MCP server that drives a browser and can also direct a short narrated demo from the same process: spotlight, camera zoom, a cursor, and a voiceover mixed with render_demo.

2. Playwright MCP already records video, including chapter cards and action callouts. Vercel’s agent-browser already records webm or mp4 and can draw a cursor. I did not find spotlight, camera zoom, or voiceover in those docs. That is the gap this server is for.

3. Install is `uvx browser-director mcp` in Claude Desktop, Cursor, or Claude Code. The old PyPI name ai-agent-browser still installs, and it warns. The GitHub repo is still named agent-browser.

4. The README clip is example.com, recorded by the server itself. The voice is espeak-ng on the machine. I did not use an OpenAI or ElevenLabs key for it.

5. I have not renamed the GitHub repo or submitted the MCP registry entry yet. Those are next, after this polish.
