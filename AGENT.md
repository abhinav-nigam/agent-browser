# Browser Director — AI agent quick reference

> **For AI agents only.** The product is browser-director. The repository is `abhinav-nigam/browser-director`. Install with `pip install browser-director` and run `browser-director-mcp`. `render_demo` muxes a recording and a voiceover; longer edits stay as ffmpeg commands from `check_environment`.

This file contains concise, functional information for automated browser control.

## First Steps (Start Here!)

At the start of any browser automation session:

```
1. get_agent_guide()      # Get this documentation via MCP (you're reading it now)
2. browser_status()       # Check capabilities, permissions, viewport
3. browser_status(port=5000) # If testing a local app, verify it is running
4. navigate(action="goto", url="http://...")
5. page(format="state")   # URL plus interactive elements
```

**Why this order?**
- `get_agent_guide()` gives you this documentation programmatically via MCP
- `browser_status()` tells you if localhost access is enabled (permissions)
- `browser_status(port=...)` verifies a local app is running BEFORE you navigate
- `page(format="state")` gives you ready-to-use selectors without needing a screenshot
- Use `page(format="state", include_text=true)` for headings and key text

**Note:** This documentation is available via `get_agent_guide()` tool. Call it with `section='selectors'|'tools'|'patterns'|'errors'` for specific sections.

## Capabilities Summary

```json
{
  "engine": "chromium",
  "selector_engines": ["css", "xpath", "text=", "id=", "placeholder=", ":has-text()", "nth="],
  "auto_wait": true,
  "default_timeout_ms": 10000,
  "localhost_support": "requires --allow-private flag",
  "mode": "mcp_server or cli"
}
```

## Selector Reference

All selectors use **Playwright's selector engine** - NOT standard `document.querySelector()`.

| Type | Syntax | Example |
|------|--------|---------|
| CSS | `selector` | `#login-btn`, `.nav-item`, `button` |
| Text (exact) | `text="..."` | `text="Sign In"` |
| Text (partial) | `text=...` | `text=Sign` |
| Has text | `button:has-text("Submit")` | Matches `<button>Submit Form</button>` |
| XPath | `xpath=...` | `xpath=//button[@type="submit"]` |
| Placeholder | `placeholder=...` | `placeholder=Enter email` |
| Nth match | `selector >> nth=N` | `.item >> nth=0` (first), `.item >> nth=-1` (last) |
| Chained | `parent >> child` | `#form >> button` |

**Important:** The `:has-text()` pseudo-selector works in `click`, `fill`, and `wait` - NOT in `evaluate` (which uses raw browser JS).

## Wait Behavior

**All interaction tools auto-wait** for elements to be:
- Attached to DOM
- Visible
- Stable (not animating)
- Enabled (for inputs)

You do NOT need to call `wait` with `until=selector` before `click` or `fill`. Only use explicit waits for:
- Dynamic content loading after actions
- Text that appears asynchronously
- URL changes after form submission

## Tool Categories

The default MCP list is 35 tools. Names from 0.3 are registered only when `BROWSER_DIRECTOR_LEGACY_TOOLS=1`, and those aliases are removed in 0.5.

### Navigation
- `navigate(action, url?)` - `action` is `goto` (requires `url`), `back`, `forward`, or `reload`. Private hosts stay blocked unless the server was started with `--allow-private`.

### Interactions (auto-wait for actionability)
- `click(selector, index?)` - Click. Omit `index` for a single match. Pass `index` (0-based) when several elements match.
- `fill(selector, text)` - Clear and set an input. `value` is still accepted as an alias of `text`.
- `type(selector, text, human?, wpm?)` - Type with key events. `human=true` paces the keystrokes.
- `select(selector, value)` - Select a dropdown option by its value.
- `hover(selector)`, `focus(selector)` - Pointer and focus.
- `press(key)` - Keyboard: "Enter", "Tab", "Escape", "ArrowDown".
- `upload(selector, file_path)` - Upload a file. The path must stay in the working directory.

### Waiting
- `wait(until, ...)` - `until` is `time` (default, `duration_ms`), `selector`, `text`, `url` (`pattern`), `load_state` (`state` is load, domcontentloaded, or networkidle), or `change` (`selector`, optional attribute `name`).

### Data
- `screenshot(name?, full_page?, quality?)` - PNG. `quality` is `optimized` or `full`.
- `read(selector, part, name?)` - `part` is `text`, `value`, or `attribute` (`name` is the attribute).
- `evaluate(script)` - Run JavaScript in the page origin.

### Assertions (PASS/FAIL, never throw)
- `assert(kind, ...)` - `kind` is `visible` (`selector`), `text` (`selector` and `text`), or `url` (`pattern`).

### Page
- `scroll(direction, smooth?, amount?, duration_ms?)` - `direction` is top, bottom, up, or down. `smooth=true` eases the scroll.
- `viewport(width, height)` - Resize the viewport.
- `inspect(part)` - `cookies`, `storage`, `console`, or `network`.
- `clear_storage()` - Clear localStorage and sessionStorage.
- `dialog(action, prompt_text?)` - Handle the next alert, confirm, or prompt.

### Agent utilities
- `browser_status(port?, host_name?)` - Capabilities, permissions, viewport, and the current page. Pass `port` to probe localhost before navigating.
- `page(format, selector?, include_text?, max_length?)` - `format` is `state` (URL, title, interactive elements; `include_text` adds headings), `markdown`, or `accessibility`. Markdown and accessibility selectors are CSS only.
- `find(mode, ...)` - `matches` (selector, `include_hidden`), `count`, `validate`, or `relative` (`anchor`, `direction` above/below/left/right/nearest, optional `target`).
- `suggest_next_actions()` - Hints from the current page (forms, errors, loading, modals).

### Demo (voice and recording need `pip install "browser-director[video]"`)
- `generate_voiceover(text, provider?, voice?, speed?, stability?, similarity_boost?, style?, use_speaker_boost?)` - OpenAI or ElevenLabs. Cached.
  - ElevenLabs: `stability` 0.3-0.4, `similarity_boost` 0.5-0.7, `style` 0.2-0.4.
  - Voices: `H2JKG8QcEaH9iUMauArc` (Abhinav), `qr9D67rNgxf5xNgv46nx` (Tarun).
- `media_duration(path, kind?)` - Audio or video length. `kind` defaults from the file extension.
- `recording(action, filename?, width?, height?)` - `action` is `start`, `stop`, or `status`.
- `annotate(action, text?, target?, position?, style?, duration_ms?)` - `action` is `add` or `clear`. Positions: above, below, left, right.
- `spotlight(action, selector?, style?, color?, pulse_ms?, dim_opacity?, duration_ms?)` - `action` is `set` or `clear`. Styles: `ring`, `spotlight`, `focus`, and `outline` (a timed debug border).
- `camera(action, selector?, level?, duration_ms?)` - `zoom`, `pan`, or `reset`. Do not move the cursor while zoomed. Level 1.0 is normal, 1.5 is 50% closer.
- `render_demo(video, output, voiceover?, music?, music_volume?)` - Mux to MP4. Stops after 120 seconds.
- `check_environment()` - ffmpeg, API keys, and ffmpeg command examples.
- `stock_music(action, ...)` - `search` (Jamendo; `client_id` or `JAMENDO_CLIENT_ID`) or `download` (`url`).
- `presentation(mode, enabled?, timestamp?)` - `mode` is `presentation` (hide scrollbars) or `freeze_time`.
- `mock(action, url_pattern?, response_body?, status?, content_type?)` - `set` or `clear`.

**Use ffmpeg directly via shell for video processing:**
```bash
# Convert WebM to MP4
ffmpeg -i recording.webm -c:v libx264 -preset fast -crf 23 output.mp4

# Add voiceover
ffmpeg -i video.mp4 -i voiceover.mp3 -c:v copy -c:a aac -shortest output.mp4

# Add background music (15% volume)
ffmpeg -i video.mp4 -i music.mp3 -filter_complex "[1:a]volume=0.15[bg];[0:a][bg]amix" -c:v copy output.mp4

# Add text overlay
ffmpeg -i video.mp4 -vf "drawtext=text='Title':fontsize=48:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2" output.mp4
```

## Response Format

All tools return:
```json
{
  "success": true|false,
  "message": "Human-readable result or error",
  "data": { ... }  // Optional, for extraction tools
}
```

**Assertions** include `[PASS]` or `[FAIL]` prefix in message.

## Common Patterns

### Fill a form and submit
```
fill("#email", text="user@example.com")
fill("#password", text="secret123")
click("button[type='submit']")
wait(until="url", pattern="/dashboard")
```

### Click by visible text
```
click("text=Sign In")
click("button:has-text('Submit')")
```

### Wait for dynamic content
```
click("#load-more")
wait(until="text", text="Results loaded")
screenshot("after-load")
```

### Check form validation
```
click("#submit")
assert(kind="visible", selector=".error-message")
assert(kind="text", selector=".error-message", text="Email is required")
```

### Handle nth element
```
click(".product-card", index=0)  // First product
find(mode="count", selector=".product-card")  // Then click the last index
```

### Read calculation results (Perception)
```
page(format="markdown", selector="#results-section")
find(mode="relative", anchor="text=Total Gain", direction="below", target="text")
// "text" mode finds nearest leaf text element, avoiding container elements
```

### Debug and verify selectors
```
spotlight(selector="#submit-btn", style="outline")
screenshot("highlighted")
find(mode="matches", selector="button")
```

### Wait for SPA updates
```
click("#calculate")
wait(until="change", selector="#results", timeout_ms=5000)
page(format="markdown", selector="#results")
```

### Mock API for testing
```
mock(action="set", url_pattern="**/api/calculate*", response_body='{"result": 12345}')
click("#calculate")
mock(action="clear")
```

### Validate before acting (prevent blind failures)
```
find(mode="validate", selector="#submit-btn")
// Returns: {valid: true, count: 1, sample_tag: "button", sample_text: "Submit"}
click("#submit-btn")  // Now safe to click
```

### Get context-aware help when stuck
```
suggest_next_actions()  // Analyze page, get relevant tool suggestions
// Returns: suggestions for forms, errors, loading states, modals, etc.
```

### Get page state with text content
```
page(format="state", include_text=true)
// Returns: interactive_elements[], text_summary: {headings[], key_text[]}
// Useful when you need both clickable elements AND page content
```

### Generate voiceover for video (Cinematic Engine)
```
// Generate voiceover audio file (OpenAI TTS)
result = generate_voiceover("Welcome to our product demo", voice="nova")
audio_path = result["data"]["path"]

// Get audio duration to pace video actions
duration = media_duration(audio_path)
// Returns: {"duration_ms": 3500, "duration_sec": 3.5}
// Use duration_ms to time your cursor movements and scrolling
```

### Record a demo video with cursor animation (Cinematic Engine)
```
// 1. Navigate to your app first
navigate(action="goto", url="https://example.com")

// 2. Start recording (virtual cursor injected but off-screen)
recording(action="start", width=1920, height=1080)

// 3. Move cursor to element (MANUAL - for cinematic control)
evaluate("window.__agentCursor.moveTo(500, 300, 800)")  // x, y, duration_ms
wait(1000)  // Let animation complete

// 4. Show click effect and perform action
evaluate("window.__agentCursor.click(500, 300)")  // Ripple effect
click("#login-btn")

// 5. Add callout annotation
annotate("Enter your email here", target="#email", position="above", style="dark")

// 6. Move cursor to next element
evaluate("window.__agentCursor.moveTo(600, 400, 600)")
wait(700)
fill("#email", "user@example.com")

// 7. Stop and get video path
result = recording(action="stop")
// Returns: {"path": "/videos/xxx.webm", "duration_sec": 5.2}
```

**Cursor API (via evaluate):**
- `window.__agentCursor.moveTo(x, y, duration_ms)` - Smooth move to position
- `window.__agentCursor.click(x, y)` - Show click ripple effect
- `window.__agentCursor.hide()` / `show()` - Toggle visibility

### Cinematic camera effects (Cinematic Engine)
```
// Zoom into an element (Ken Burns effect)
camera(action="zoom", selector="header", level=1.5, duration_ms=1000)
wait(until="time", duration_ms=1200)

// Pan to another element
camera(action="pan", selector="footer", duration_ms=800)
wait(until="time", duration_ms=900)

// Reset to normal view
camera(action="reset", duration_ms=600)
wait(700)
```

**Camera notes:**
- Camera uses CSS transforms, preserving responsive layouts (unlike viewport resize)
- Always wait for animation to complete before next action
- Combine with annotations for professional callout effects
- Works during video recording to create dynamic visuals

### Complete video production workflow (Cinematic Engine)
```
// ============================================
// PHASE 1: PREPARATION (do this first!)
// ============================================

// 1. Check environment
check_environment()
// Returns: {ffmpeg: true, elevenlabs_key: true, jamendo_key: true, errors: []}

// 2. Generate voiceover FIRST - timing drives everything
vo = generate_voiceover(
    text="Welcome to our product demo. Watch the key features in action.",
    voice="H2JKG8QcEaH9iUMauArc",   // Abhinav - warm, natural
    provider="elevenlabs",
    stability=0.35,                 // More expressive (less robotic)
    similarity_boost=0.6,           // Balanced clarity
    style=0.3                       // Some emotion
)
vo_duration = media_duration(vo["data"]["path"])
// Know your audio is ~8 seconds - plan video actions accordingly

// 3. Find background music
tracks = stock_music(action="search", query="corporate inspiring", instrumental=true, speed="medium")
music = stock_music(action="download", url=tracks["data"]["tracks"][0]["download_url"])

// ============================================
// PHASE 2: RECORDING (visual capture)
// ============================================

recording(action="start", width=1920, height=1080)
presentation(mode="presentation", enabled=true)

// Navigate
navigate(action="goto", url="https://example.com")
wait(500)

// Add annotation callout
annotate("Welcome!", style="dark", position="top-right")
wait(2000)

// Spotlight with focus effect (ring + dim)
spotlight(selector="h1", style="focus", color="#3b82f6", dim_opacity=0.7)
wait(3000)
spotlight(action="clear")

// Camera zoom
camera(action="zoom", selector="h1", level=1.5, duration_ms=1000)
wait(until="time", duration_ms=1500)
camera(action="reset", duration_ms=800)
wait(500)

// Smooth scroll
annotate(action="clear")
scroll(direction="down", smooth=true, amount=300, duration_ms=1000)
wait(500)

// Ring highlight on content
spotlight(selector="p", style="ring", color="#10b981", pulse_ms=1200)
annotate("Key information", style="light", position="right")
wait(2000)

// Cleanup
spotlight(action="clear")
annotate(action="clear")
result = recording(action="stop")

// ============================================
// PHASE 3: POST-PRODUCTION (use ffmpeg via shell)
// ============================================
// NOTE: Use ffmpeg directly to avoid MCP timeout issues.
// check_environment() returns full ffmpeg command examples!

raw_video = result["data"]["path"]  // WebM from recording

// Run in shell (not as MCP tools):
// 1. Convert: ffmpeg -i recording.webm -c:v libx264 -preset fast output.mp4
// 2. Add voice: ffmpeg -i output.mp4 -i voice.mp3 -c:v copy -c:a aac final_with_voice.mp4
// 3. Add music: ffmpeg -i final_with_voice.mp4 -i music.mp3 -filter_complex "[1:a]volume=0.15[bg];[0:a][bg]amix" -c:v copy final.mp4
// 4. Add title: ffmpeg -i final.mp4 -vf "drawtext=text='Demo':fontsize=72:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2" output.mp4
```

### Spotlight effects (Cinematic Engine)
```
// Ring: Glowing pulsing border around element
spotlight(selector="button.cta", style="ring", color="#3b82f6", pulse_ms=1500)

// Spotlight: Dims entire page except target element
spotlight(selector="#hero", style="spotlight", dim_opacity=0.7)

// Focus: Ring + spotlight combined (maximum impact)
spotlight(selector=".feature", style="focus", color="#10b981", dim_opacity=0.6)

// Always clear before applying a new effect
spotlight(action="clear")
```

### Text overlays (ffmpeg via shell)
```bash
# Centered title (visible 0-4 seconds)
ffmpeg -i input.mp4 -vf "drawtext=text='Welcome to Our Demo':fontsize=64:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2:enable='between(t,0,4)'" -c:a copy with_title.mp4

# Bottom caption (visible 10-15 seconds)
ffmpeg -i with_title.mp4 -vf "drawtext=text='Key Feature':fontsize=36:fontcolor=white:x=(w-text_w)/2:y=h-50:enable='between(t,10,15)'" -c:a copy with_caption.mp4
```

### Multi-scene video concatenation (ffmpeg via shell)
```bash
# Record multiple scenes (produces scene1.webm, scene2.webm)
recording(action="start", width=1920, height=1080)
# ... scene 1 actions ...
recording(action="stop")

recording(action="start", width=1920, height=1080)
# ... scene 2 actions ...
recording(action="stop")

# Concatenate in shell:
# 1. Create list file
echo "file 'scene1.webm'" > list.txt
echo "file 'scene2.webm'" >> list.txt

# 2. Join clips
ffmpeg -f concat -safe 0 -i list.txt -c:v libx264 -c:a aac combined.mp4
```

**Cinematic Engine best practices:**
- **Generate voiceover first** - Audio duration determines video pacing
- **Use check_environment()** - Get ffmpeg command examples and verify setup
- **Use ffmpeg via shell** - Avoids MCP timeout issues with long operations
- **Use `-c:v copy`** - Skip video re-encoding when possible (much faster)
- **Use presentation mode** - Cleaner visuals without scrollbars
- **Wait after effects** - Let animations complete (wait > duration_ms)
- **Layer effects** - Combine spotlight + annotation for emphasis
- **Keep music subtle** - Use `volume=0.15` in ffmpeg for background music
- **Add titles in post** - Text overlays more flexible than annotations
- **Clear before switching** - Always `spotlight` with `action=clear` before a new spotlight

## Tool Safety Levels

Use `get_agent_guide(section='safety')` for full details.

| Level | Tools | Retry Strategy |
|-------|-------|----------------|
| **SAFE** (read-only) | page, find, read, screenshot, assert, wait, inspect | Retry freely |
| **MUTATING** | click, fill, type, upload, scroll, navigate | Retry with caution |
| **EXTERNAL** | click buy/submit, fill payment forms | Confirm before retry |

## Capability Negotiation

`browser_status()` returns capability flags to branch logic:
```json
{
  "capabilities": {
    "javascript": true,
    "clipboard": false,  // Only in headed mode
    "file_download": true,
    "network_interception": true  // mock is available
  }
}
```

## Localhost/Private IP Access

By default, private IPs (localhost, 127.0.0.1, 192.168.x.x, etc.) are **blocked**.

To test local apps, the server must be started with `--allow-private`:
```
browser-director-mcp --allow-private
```

Check `browser_status()` to verify if private access is enabled.

## Security: Sensitive Field Masking

`page` and `find` automatically mask values for sensitive fields to prevent credential leakage.

**Masked patterns** (in field name or id):
- `password`, `secret`, `token`, `key`, `credential`
- `ssn`, `cvv`, `pin`

**Example output:**
```json
{"id": "password", "type": "password", "value": "[MASKED]"}
{"id": "api_token", "type": "text", "value": "[MASKED]"}
{"id": "username", "type": "text", "value": "actual_value"}
```

## Error Handling

| Error Pattern | Likely Cause | Solution |
|---------------|--------------|----------|
| "Timeout exceeded" | Element not found or not actionable | Use `wait` with `until=selector`, check the selector |
| "strict mode violation" | Multiple elements match | Use a more specific selector or `click` with `index` |
| "Private IP targets are blocked" | Trying to access localhost | Need `--allow-private` flag |
| "element is not visible" | Hidden or off-screen | Scroll or check display state |

## Performance Tips

1. **Don't over-wait**: Tools auto-wait. Remove unnecessary `wait()` calls.
2. **Use `text=` selectors**: More resilient than CSS when IDs change.
3. **Batch reads**: Get multiple values in one turn when possible.
4. **Screenshot strategically**: Only when visual verification needed.

## File-Based State (CLI Mode Only)

In CLI mode, state is persisted to `.agent_browser/{session_id}/`:
- `state.json` - Current URL, session info
- `console.json` - Console log
- `network.json` - Network requests

You can read these directly instead of calling tools for state inspection.
