# ai-agent-browser

This package is a compatibility shim. The project is now **[browser-director](https://github.com/abhinav-nigam/browser-director)**.

```bash
pip install browser-director
```

Installing `ai-agent-browser` pulls in `browser-director` and adds a deprecated `agent_browser` import that warns and re-exports it. The `agent-browser` and `agent-browser-mcp` commands ship with `browser-director` and print a deprecation warning.

Keep this shim's version equal to the `browser-director` release it depends on.
