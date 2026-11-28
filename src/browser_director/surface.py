"""MCP tool surface for 0.4.

The default list is the 35 consolidated tools. Set
``BROWSER_DIRECTOR_LEGACY_TOOLS=1`` to also register the 0.3 names.
Those aliases are removed in 0.5.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Literal, Optional, cast

from .registry import EFFECT, READ, READ_NET, WRITE, WRITE_NET, register
from .results import ToolResult

if TYPE_CHECKING:
    from .mcp import BrowserServer

LOGGER = logging.getLogger(__name__)

_LEGACY_WARNED = False


def legacy_tools_enabled() -> bool:
    return os.environ.get("BROWSER_DIRECTOR_LEGACY_TOOLS", "").strip().lower() in {"1", "true", "yes"}


def register_canonical_tools(host: BrowserServer) -> None:
    """Register the default tool list, plus legacy aliases when the flag is on."""

    mcp = host.server

    async def navigate(
        action: Literal["goto", "back", "forward", "reload"] = "goto",
        url: Optional[str] = None,
    ) -> ToolResult:
        """Open a URL or move through history. action=goto requires url."""

        if action == "goto":
            if not url:
                return {"success": False, "message": "navigate action=goto requires url"}
            return await host.goto(url)
        if action == "back":
            return await host.back()
        if action == "forward":
            return await host.forward()
        if action == "reload":
            return await host.reload()
        return {"success": False, "message": f"Unknown navigate action: {action}"}

    async def click(selector: str, index: Optional[int] = None) -> ToolResult:
        """Click a matching element. Omit index for a single match. Pass index to click one of several matches."""

        if index is None:
            return await host.click(selector)
        return await host.click_nth(selector, index)

    async def fill(selector: str, text: Optional[str] = None, value: Optional[str] = None) -> ToolResult:
        """Clear an input and set its text. value is accepted as a deprecated alias of text."""

        content = text if text is not None else value
        if content is None:
            return {"success": False, "message": "fill requires text"}
        return await host.fill(selector, content)

    async def type_into(selector: str, text: str, human: bool = False, wpm: int = 60) -> ToolResult:
        """Type into an element. human=true paces the keystrokes."""

        if human:
            return await host.type_human(selector, text, wpm=wpm)
        return await host.type_text(selector, text)

    async def select(selector: str, value: str) -> ToolResult:
        """Select a dropdown option by its value."""

        return await host.select(selector, value)

    async def hover(selector: str) -> ToolResult:
        """Hover the pointer over an element."""

        return await host.hover(selector)

    async def focus(selector: str) -> ToolResult:
        """Focus an element."""

        return await host.focus(selector)

    async def press(key: str) -> ToolResult:
        """Press a keyboard key, such as Enter, Tab, or Escape."""

        return await host.press(key)

    async def upload(selector: str, file_path: str) -> ToolResult:
        """Upload a file through an input element. The path must stay in the working directory."""

        return await host.upload(selector, file_path)

    async def wait(
        until: Literal["time", "selector", "text", "url", "load_state", "change"] = "time",
        duration_ms: int = 1000,
        selector: Optional[str] = None,
        text: Optional[str] = None,
        pattern: Optional[str] = None,
        state: str = "networkidle",
        timeout_ms: int = 10000,
        name: Optional[str] = None,
    ) -> ToolResult:
        """Wait for time, a selector, text, a URL pattern, a load state, or a DOM change."""

        if until == "time":
            return await host.wait(duration_ms)
        if until == "selector":
            if not selector:
                return {"success": False, "message": "wait until=selector requires selector"}
            return await host.wait_for(selector, timeout_ms=timeout_ms)
        if until == "text":
            if text is None:
                return {"success": False, "message": "wait until=text requires text"}
            return await host.wait_for_text(text, timeout_ms=timeout_ms)
        if until == "url":
            if not pattern:
                return {"success": False, "message": "wait until=url requires pattern"}
            return await host.wait_for_url(pattern, timeout_ms=timeout_ms)
        if until == "load_state":
            return await host.wait_for_load_state(state)
        if until == "change":
            if not selector:
                return {"success": False, "message": "wait until=change requires selector"}
            return await host.wait_for_change(selector, attribute=name, timeout_ms=timeout_ms)
        return {"success": False, "message": f"Unknown wait until: {until}"}

    async def screenshot(
        name: Optional[str] = None,
        full_page: bool = True,
        quality: str = "optimized",
    ) -> ToolResult:
        """Save a PNG screenshot. quality is optimized or full."""

        return await host.screenshot(name=name, full_page=full_page, quality=quality)

    async def read(
        selector: str,
        part: Literal["text", "value", "attribute"] = "text",
        name: Optional[str] = None,
    ) -> ToolResult:
        """Read an element's text, form value, or attribute. name is required for attribute."""

        if part == "text":
            return await host.text(selector)
        if part == "value":
            return await host.value(selector)
        if part == "attribute":
            if not name:
                return {"success": False, "message": "read part=attribute requires name"}
            return await host.attr(selector, name)
        return {"success": False, "message": f"Unknown read part: {part}"}

    async def evaluate(script: str) -> ToolResult:
        """Run JavaScript in the page. This is arbitrary code in the page origin."""

        return await host.evaluate(script)

    async def assert_page(
        kind: Literal["visible", "text", "url"],
        selector: Optional[str] = None,
        text: Optional[str] = None,
        pattern: Optional[str] = None,
    ) -> ToolResult:
        """Check visibility, element text, or the URL. Returns PASS or FAIL and does not throw."""

        if kind == "visible":
            if not selector:
                return {"success": False, "message": "assert kind=visible requires selector"}
            return await host.assert_visible(selector)
        if kind == "text":
            if not selector or text is None:
                return {"success": False, "message": "assert kind=text requires selector and text"}
            return await host.assert_text(selector, text)
        if kind == "url":
            if not pattern:
                return {"success": False, "message": "assert kind=url requires pattern"}
            return await host.assert_url(pattern)
        return {"success": False, "message": f"Unknown assert kind: {kind}"}

    async def scroll(
        direction: str,
        smooth: bool = False,
        amount: int = 500,
        duration_ms: int = 800,
    ) -> ToolResult:
        """Scroll the page. direction is up, down, top, or bottom. smooth uses the eased scroll."""

        if smooth:
            return await host.smooth_scroll(direction, amount=amount, duration_ms=duration_ms)
        return await host.scroll(direction)

    async def viewport(width: int, height: int) -> ToolResult:
        """Resize the viewport."""

        return await host.viewport(width, height)

    async def inspect(part: Literal["cookies", "storage", "console", "network"]) -> ToolResult:
        """Read cookies, web storage, the console log, or the network log."""

        if part == "cookies":
            return await host.cookies()
        if part == "storage":
            return await host.storage()
        if part == "console":
            return await host.console()
        if part == "network":
            return await host.network()
        return {"success": False, "message": f"Unknown inspect part: {part}"}

    async def clear_storage() -> ToolResult:
        """Clear localStorage and sessionStorage."""

        return await host.clear()

    async def dialog(action: str, prompt_text: str = "") -> ToolResult:
        """Handle the next alert, confirm, or prompt."""

        return await host.dialog(action, prompt_text)

    async def page(
        format: Literal["state", "markdown", "accessibility"] = "state",
        selector: Optional[str] = None,
        include_text: bool = False,
        max_length: int = 8000,
    ) -> ToolResult:
        """Read the page. state includes the URL and interactive elements. markdown and accessibility are the other views."""

        if format == "state":
            return await host.page_state(include_text=include_text)
        if format == "markdown":
            return await host.get_page_markdown(selector=selector, max_length=max_length)
        if format == "accessibility":
            return await host.get_accessibility_tree(selector=selector, max_length=max_length)
        return {"success": False, "message": f"Unknown page format: {format}"}

    async def find(
        mode: Literal["matches", "count", "validate", "relative"] = "matches",
        selector: Optional[str] = None,
        include_hidden: bool = False,
        anchor: Optional[str] = None,
        direction: Optional[str] = None,
        target: Optional[str] = None,
        max_distance: int = 500,
    ) -> ToolResult:
        """Find elements, count them, validate a selector, or search relative to an anchor."""

        if mode == "matches":
            if not selector:
                return {"success": False, "message": "find mode=matches requires selector"}
            return await host.find_elements(selector, include_hidden=include_hidden)
        if mode == "count":
            if not selector:
                return {"success": False, "message": "find mode=count requires selector"}
            return await host.count(selector)
        if mode == "validate":
            if not selector:
                return {"success": False, "message": "find mode=validate requires selector"}
            return await host.validate_selector(selector)
        if mode == "relative":
            if not anchor or not direction:
                return {"success": False, "message": "find mode=relative requires anchor and direction"}
            return await host.find_relative(anchor, direction, target=target, max_distance=max_distance)
        return {"success": False, "message": f"Unknown find mode: {mode}"}

    async def browser_status(port: Optional[int] = None, host_name: str = "localhost") -> ToolResult:
        """Report browser status. Pass port to probe localhost before navigating."""

        if port is None:
            return await host.browser_status()
        return await host.check_local_port(port, host=host_name)

    async def get_agent_guide(section: Optional[str] = None) -> ToolResult:
        """Read the agent guide. Optional section: selectors, tools, patterns, errors, or safety."""

        return await host.get_agent_guide(section)

    async def suggest_next_actions() -> ToolResult:
        """Suggest the next actions from the current page."""

        return await host.suggest_next_actions()

    async def spotlight(
        action: Literal["set", "clear"] = "set",
        selector: Optional[str] = None,
        style: str = "ring",
        color: str = "#3b82f6",
        pulse_ms: int = 1500,
        dim_opacity: float = 0.5,
        duration_ms: int = 2000,
    ) -> ToolResult:
        """Spotlight an element, or clear it. style=outline draws a timed debug border."""

        if action == "clear":
            return await host.clear_spotlight()
        if not selector:
            return {"success": False, "message": "spotlight action=set requires selector"}
        if style == "outline":
            return await host.highlight(selector, color=color, duration_ms=duration_ms)
        return await host.spotlight(selector, style=style, color=color, pulse_ms=pulse_ms, dim_opacity=dim_opacity)

    async def mock(
        action: Literal["set", "clear"] = "set",
        url_pattern: Optional[str] = None,
        response_body: Optional[str] = None,
        status: int = 200,
        content_type: str = "application/json",
    ) -> ToolResult:
        """Mock a network response, or clear every mock."""

        if action == "clear":
            return await host.clear_mocks()
        if not url_pattern or response_body is None:
            return {"success": False, "message": "mock action=set requires url_pattern and response_body"}
        return await host.mock_network(url_pattern, response_body, status=status, content_type=content_type)

    async def generate_voiceover(
        text: str,
        provider: str = "openai",
        voice: str = "alloy",
        speed: float = 1.0,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
        style: Optional[float] = None,
        use_speaker_boost: Optional[bool] = None,
    ) -> ToolResult:
        """Generate narration audio. Requires the video extra and a provider API key."""

        return await host.generate_voiceover(
            text,
            provider=provider,
            voice=voice,
            speed=speed,
            stability=stability,
            similarity_boost=similarity_boost,
            style=style,
            use_speaker_boost=use_speaker_boost,
        )

    async def media_duration(path: str, kind: Optional[Literal["audio", "video"]] = None) -> ToolResult:
        """Duration of an audio or video file. kind defaults from the file extension."""

        resolved = kind
        if resolved is None:
            suffix = path.lower().rsplit(".", 1)[-1] if "." in path else ""
            resolved = "audio" if suffix in {"mp3", "wav", "m4a", "aac", "ogg", "flac"} else "video"
        if resolved == "audio":
            return await host.get_audio_duration(path)
        return await host.get_video_duration(path)

    async def recording(
        action: Literal["start", "stop", "status"] = "status",
        filename: str = "recording",
        width: int = 1920,
        height: int = 1080,
    ) -> ToolResult:
        """Start, stop, or inspect the screen recording."""

        if action == "start":
            return await host.start_recording(filename=filename, width=width, height=height)
        if action == "stop":
            return await host.stop_recording()
        if action == "status":
            return await host.recording_status()
        return {"success": False, "message": f"Unknown recording action: {action}"}

    async def annotate(
        action: Literal["add", "clear"] = "add",
        text: Optional[str] = None,
        target: Optional[str] = None,
        position: str = "above",
        style: str = "light",
        duration_ms: int = 0,
    ) -> ToolResult:
        """Add a floating label, or clear every label."""

        if action == "clear":
            return await host.clear_annotations()
        if text is None:
            return {"success": False, "message": "annotate action=add requires text"}
        return await host.annotate(text, target=target, position=position, style=style, duration_ms=duration_ms)

    async def camera(
        action: Literal["zoom", "pan", "reset"],
        selector: Optional[str] = None,
        level: float = 1.5,
        duration_ms: int = 800,
    ) -> ToolResult:
        """Zoom, pan, or reset the recording camera. Do not move the cursor while zoomed."""

        if action == "reset":
            return await host.camera_reset(duration_ms=duration_ms)
        if not selector:
            return {"success": False, "message": f"camera action={action} requires selector"}
        if action == "zoom":
            return await host.camera_zoom(selector, level=level, duration_ms=duration_ms)
        if action == "pan":
            return await host.camera_pan(selector, duration_ms=duration_ms)
        return {"success": False, "message": f"Unknown camera action: {action}"}

    async def render_demo(
        video: str,
        output: str,
        voiceover: Optional[str] = None,
        music: Optional[str] = None,
        music_volume: float = 0.15,
    ) -> ToolResult:
        """Mux a recording with optional voiceover and music into an MP4."""

        return await host.render_demo(video, output, voiceover=voiceover, music=music, music_volume=music_volume)

    async def check_environment() -> ToolResult:
        """Check ffmpeg and API keys, and return ffmpeg command examples."""

        return await host.check_environment()

    async def stock_music(
        action: Literal["search", "download"] = "search",
        query: Optional[str] = None,
        tags: Optional[str] = None,
        instrumental: bool = True,
        speed: Optional[str] = None,
        min_duration: Optional[int] = None,
        max_duration: Optional[int] = None,
        limit: int = 10,
        client_id: Optional[str] = None,
        url: Optional[str] = None,
        output: Optional[str] = None,
        filename: Optional[str] = None,
    ) -> ToolResult:
        """Search Jamendo, or download a track URL."""

        if action == "search":
            return await host.list_stock_music(
                query=query,
                tags=tags,
                instrumental=instrumental,
                speed=speed,
                min_duration=min_duration,
                max_duration=max_duration,
                limit=limit,
                client_id=client_id,
            )
        if action == "download":
            if not url:
                return {"success": False, "message": "stock_music action=download requires url"}
            return await host.download_stock_music(url, output=output, filename=filename)
        return {"success": False, "message": f"Unknown stock_music action: {action}"}

    async def presentation(
        mode: Literal["presentation", "freeze_time"],
        enabled: bool = True,
        timestamp: Optional[str] = None,
    ) -> ToolResult:
        """Turn presentation mode on or off, or freeze the page clock."""

        if mode == "presentation":
            return await host.set_presentation_mode(enabled)
        if mode == "freeze_time":
            return await host.freeze_time(timestamp)
        return {"success": False, "message": f"Unknown presentation mode: {mode}"}

    specs = [
        (navigate, "navigate", WRITE_NET),
        (click, "click", WRITE),
        (fill, "fill", WRITE),
        (type_into, "type", WRITE),
        (select, "select", WRITE),
        (hover, "hover", WRITE),
        (focus, "focus", WRITE),
        (press, "press", WRITE),
        (upload, "upload", WRITE),
        (wait, "wait", READ),
        (screenshot, "screenshot", EFFECT),
        (read, "read", READ),
        (evaluate, "evaluate", WRITE_NET),
        (assert_page, "assert", READ),
        (scroll, "scroll", WRITE),
        (viewport, "viewport", WRITE),
        (inspect, "inspect", READ),
        (clear_storage, "clear_storage", WRITE),
        (dialog, "dialog", WRITE),
        (page, "page", READ),
        (find, "find", READ),
        (browser_status, "browser_status", READ),
        (get_agent_guide, "get_agent_guide", READ),
        (suggest_next_actions, "suggest_next_actions", READ),
        (spotlight, "spotlight", EFFECT),
        (mock, "mock", WRITE),
        (generate_voiceover, "generate_voiceover", WRITE_NET),
        (media_duration, "media_duration", READ),
        (recording, "recording", WRITE),
        (annotate, "annotate", EFFECT),
        (camera, "camera", EFFECT),
        (render_demo, "render_demo", WRITE),
        (check_environment, "check_environment", READ),
        (stock_music, "stock_music", READ_NET),
        (presentation, "presentation", EFFECT),
    ]
    for fn, name, hints in specs:
        register(mcp, cast(Callable[..., Any], fn), name=name, annotations=hints)

    if legacy_tools_enabled():
        global _LEGACY_WARNED
        if not _LEGACY_WARNED:
            LOGGER.warning(
                "BROWSER_DIRECTOR_LEGACY_TOOLS is on. Deprecated tool names are registered "
                "and will be removed in 0.5."
            )
            _LEGACY_WARNED = True
        _register_legacy(host)


def _deprecated(replacement: str, fn: object) -> str:
    body = (getattr(fn, "__doc__", None) or "").strip()
    return f"Deprecated. Use {replacement} instead.\n\n{body}"


def _register_legacy(host: BrowserServer) -> None:
    mcp = host.server
    aliases = [
        (host.goto, "goto", "navigate action=goto", WRITE_NET),
        (host.back, "back", "navigate action=back", WRITE_NET),
        (host.forward, "forward", "navigate action=forward", WRITE_NET),
        (host.reload, "reload", "navigate action=reload", WRITE_NET),
        (host.get_url, "get_url", "page format=state", READ),
        (host.click_nth, "click_nth", "click with index", WRITE),
        (host.type_human, "type_human", "type human=true", WRITE),
        (host.wait_for, "wait_for", "wait until=selector", READ),
        (host.wait_for_text, "wait_for_text", "wait until=text", READ),
        (host.wait_for_url, "wait_for_url", "wait until=url", READ),
        (host.wait_for_load_state, "wait_for_load_state", "wait until=load_state", READ),
        (host.wait_for_change, "wait_for_change", "wait until=change", READ),
        (host.text, "text", "read part=text", READ),
        (host.value, "value", "read part=value", READ),
        (host.attr, "attr", "read part=attribute", READ),
        (host.assert_visible, "assert_visible", "assert kind=visible", READ),
        (host.assert_text, "assert_text", "assert kind=text", READ),
        (host.assert_url, "assert_url", "assert kind=url", READ),
        (host.smooth_scroll, "smooth_scroll", "scroll smooth=true", WRITE),
        (host.cookies, "cookies", "inspect part=cookies", READ),
        (host.storage, "storage", "inspect part=storage", READ),
        (host.console, "console", "inspect part=console", READ),
        (host.network, "network", "inspect part=network", READ),
        (host.clear, "clear", "clear_storage", WRITE),
        (host.page_state, "page_state", "page format=state", READ),
        (host.get_page_markdown, "get_page_markdown", "page format=markdown", READ),
        (host.get_accessibility_tree, "get_accessibility_tree", "page format=accessibility", READ),
        (host.find_elements, "find_elements", "find mode=matches", READ),
        (host.count, "count", "find mode=count", READ),
        (host.validate_selector, "validate_selector", "find mode=validate", READ),
        (host.find_relative, "find_relative", "find mode=relative", READ),
        (host.check_local_port, "check_local_port", "browser_status with port", READ_NET),
        (host.highlight, "highlight", "spotlight style=outline", EFFECT),
        (host.clear_spotlight, "clear_spotlight", "spotlight action=clear", EFFECT),
        (host.mock_network, "mock_network", "mock action=set", WRITE),
        (host.clear_mocks, "clear_mocks", "mock action=clear", EFFECT),
        (host.get_audio_duration, "get_audio_duration", "media_duration", READ),
        (host.get_video_duration, "get_video_duration", "media_duration", READ),
        (host.start_recording, "start_recording", "recording action=start", WRITE),
        (host.stop_recording, "stop_recording", "recording action=stop", WRITE),
        (host.recording_status, "recording_status", "recording action=status", READ),
        (host.clear_annotations, "clear_annotations", "annotate action=clear", EFFECT),
        (host.camera_zoom, "camera_zoom", "camera action=zoom", EFFECT),
        (host.camera_pan, "camera_pan", "camera action=pan", EFFECT),
        (host.camera_reset, "camera_reset", "camera action=reset", EFFECT),
        (host.list_stock_music, "list_stock_music", "stock_music action=search", READ_NET),
        (host.download_stock_music, "download_stock_music", "stock_music action=download", WRITE_NET),
        (host.set_presentation_mode, "set_presentation_mode", "presentation mode=presentation", EFFECT),
        (host.freeze_time, "freeze_time", "presentation mode=freeze_time", EFFECT),
    ]
    for fn, name, replacement, hints in aliases:
        bound = cast(Callable[..., Any], fn)
        mcp.tool(
            name=name,
            description=_deprecated(replacement, bound),
            annotations=hints,
            structured_output=True,
        )(bound)
