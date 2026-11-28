# X thread draft

First person, for Abhinav Nigam. Not posted.

1. I published browser-director 0.3.0 on PyPI. It is an MCP server that drives a browser and can also direct a short narrated demo from the same process: spotlight, camera zoom, a cursor, and a voiceover mixed with render_demo.

2. Playwright MCP already records video, including chapter cards and action callouts. Vercel’s agent-browser already records webm or mp4 and can draw a cursor. I did not find spotlight, camera zoom, or voiceover in those docs. That is the gap this server is for.

3. Install is `uvx browser-director mcp` in Claude Desktop, Cursor, or Claude Code. The old PyPI name ai-agent-browser still installs, and it warns. The GitHub repo is abhinav-nigam/browser-director.

4. The README clip is the English Wikipedia article for the Model Context Protocol, recorded by the server itself. The voice is OpenAI tts-1-hd, voice nova. The gif is a 13 second highlight of the spotlight and zoom. The mp4 is about 50 seconds.

5. The GitHub repo is abhinav-nigam/browser-director. It is on PyPI as browser-director 0.3.0, and it is listed in the MCP registry as io.github.abhinav-nigam/browser-director.
