"""
Cinematic Engine - Video production tools for AI agents.

This package provides tools for creating marketing-grade video content:
- Phase 1: Voice & Timing (TTS, audio duration)
- Phase 2: Recording & Virtual Actor (video capture, cursor, annotations)
- Phase 3: Camera Control (zoom, pan)
- Phase 4: Post-Production (audio/video merging, background music, stock music library)
- Phase 5: Polish (smooth scrolling, human-like typing, presentation mode)

Usage:
    class BrowserServer(CinematicMixin):
        def __init__(self):
            # Initialize cinematic state
            self._init_cinematic_state()
            ...

    # Then register tools:
    server.tool()(self.generate_voiceover)
    server.tool()(self.start_recording)
    ...
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any, Optional, TYPE_CHECKING

from .tts import TTSMixin
from .recording import RecordingMixin
from .annotations import AnnotationMixin
from .camera import CameraMixin
from .postproduction import PostProductionMixin
from .polish import PolishMixin

if TYPE_CHECKING:
    from playwright.async_api import Browser, BrowserContext, Page

__all__ = [
    "CinematicMixin",
    "TTSMixin",
    "RecordingMixin",
    "AnnotationMixin",
    "CameraMixin",
    "PostProductionMixin",
    "PolishMixin",
]


class CinematicMixin(TTSMixin, RecordingMixin, AnnotationMixin, CameraMixin, PostProductionMixin, PolishMixin):
    """
    Combined mixin providing all Cinematic Engine tools for video production.

    ## WORKFLOW GUIDE (Critical - Read This First!)

    Creating a marketing video follows this 3-phase workflow:

    MCP clients use the 0.4 names below. Python methods keep the older names.

    ### Phase 1: PREPARATION (do first!)
    1. check_environment() - Verify ffmpeg and API keys
    2. generate_voiceover() - Create narration FIRST (duration drives pacing)
    3. media_duration(path) - Know exact timing for video actions
    4. stock_music action=search, then action=download - Get background music

    ### Phase 2: RECORDING
    1. recording(action=start, width=1920, height=1080) - Begin capture
    2. presentation(mode=presentation, enabled=true) - Hide scrollbars
    3. navigate(action=goto, url=...) - Open the page
    4. annotate(action=add) - Add floating text callouts
    5. spotlight() - Highlight elements (ring, spotlight, focus, outline)
    6. camera(action=zoom or pan) - Cinematic camera effects
    7. scroll(smooth=true) - Professional scrolling
    8. wait(until=time) - Let animations complete (wait longer than the animation)
    9. spotlight(action=clear) and annotate(action=clear) - Clean up effects
    10. recording(action=stop) - End capture, get video path

    ### Phase 3: POST-PRODUCTION
    1. render_demo() - Mux the recording with voiceover and optional music
    2. ffmpeg via shell - Ken Burns, titles, and multi-clip edits (see check_environment)

    ## KEY BEST PRACTICES
    - Generate voiceover FIRST - audio duration determines video pacing
    - Convert WebM to MP4 after recording for faster processing
    - Use merge_audio_video(fast=True) to skip video re-encoding (default)
    - Control per-track volume: audio_tracks=[{path, start_ms, volume: 1.2}]
    - Always wait() after effects - let animations complete
    - Keep music at 10-15% volume - voice should dominate
    - Silent videos work - add_background_music() handles them gracefully
    - Use spotlight(style="focus") for maximum visual impact
    - Clear effects before switching to new ones
    - Use presentation_mode for cleaner visuals

    ## MCP tools

    Voice and timing: generate_voiceover, media_duration
    Recording: recording
    Annotations: annotate
    Spotlight: spotlight
    Camera: camera
    Export: render_demo, check_environment
    Stock music: stock_music
    Polish: scroll, type, presentation

    Required state variables (call _init_cinematic_state() in __init__):
    - _tts_client: Optional[Any] - Lazy-loaded TTS client
    - _audio_cache_dir: Path - Directory for cached audio files
    - _recording: bool - Recording state flag
    - _video_dir: Path - Directory for video files
    - _video_path: Optional[Path] - Current video file path
    - _recording_start_time: Optional[float] - Recording start timestamp
    - _cursor_injected: bool - Whether cursor is injected
    - _saved_url: Optional[str] - URL saved before context recreation
    - _lock: asyncio.Lock - Thread safety lock

    Required from host class:
    - browser: Optional[Browser] - Playwright browser
    - context: Optional[BrowserContext] - Browser context
    - page: Optional[Page] - Current page
    - headless: bool - Headless mode flag
    - start(headless: bool) - Method to start browser
    - _ensure_page() -> Page - Method to get current page
    - _handle_console - Console event handler
    - _handle_request_finished - Network event handler
    """

    # Type hints for state variables
    _tts_client: Optional[Any]
    _audio_cache_dir: Path
    _recording: bool
    _video_dir: Path
    _video_path: Optional[Path]
    _recording_start_time: Optional[float]
    _cursor_injected: bool
    _saved_url: Optional[str]
    _lock: asyncio.Lock
    browser: Optional["Browser"]
    context: Optional["BrowserContext"]
    page: Optional["Page"]
    headless: bool

    def _init_cinematic_state(self) -> None:
        """
        Initialize all Cinematic Engine state variables.

        Call this in your __init__ method before _register_tools().
        """
        # Phase 1: Voice & Timing
        self._tts_client: Optional[Any] = None
        self._audio_cache_dir = Path("audio_cache")

        # Phase 2: Recording & Virtual Actor
        self._recording = False
        self._video_dir = Path("videos")
        self._video_path: Optional[Path] = None
        self._recording_start_time: Optional[float] = None
        self._cursor_injected = False
        self._saved_url: Optional[str] = None

    def _register_cinematic_tools(self, server: Any) -> None:
        """
        Register all Cinematic Engine tools with the MCP server.

        Call this in your _register_tools() method.

        Args:
            server: MCPServer instance
        """

        from ..registry import EFFECT, READ, READ_NET, WRITE, WRITE_NET, register

        # Phase 1: Voice & Timing
        register(server, self.generate_voiceover, annotations=WRITE_NET)
        register(server, self.get_audio_duration, annotations=READ)

        # Phase 2: Recording & Virtual Actor
        register(server, self.start_recording, annotations=WRITE)
        register(server, self.stop_recording, annotations=WRITE)
        register(server, self.recording_status, annotations=READ)
        register(server, self.annotate, annotations=EFFECT)
        register(server, self.clear_annotations, annotations=EFFECT)
        register(server, self.spotlight, annotations=EFFECT)
        register(server, self.clear_spotlight, annotations=EFFECT)

        # Phase 3: Camera Control
        register(server, self.camera_zoom, annotations=EFFECT)
        register(server, self.camera_pan, annotations=EFFECT)
        register(server, self.camera_reset, annotations=EFFECT)

        # Phase 4: Post-production. render_demo covers the common mux.
        # Ken Burns, titles, and multi-clip edits stay as ffmpeg examples.
        register(server, self.check_environment, annotations=READ)
        register(server, self.get_video_duration, annotations=READ)
        register(server, self.list_stock_music, annotations=READ_NET)
        register(server, self.download_stock_music, annotations=WRITE_NET)
        register(server, self.render_demo, annotations=WRITE)

        # Phase 5: Polish
        register(server, self.smooth_scroll, annotations=WRITE)
        register(server, self.type_human, annotations=WRITE)
        register(server, self.set_presentation_mode, annotations=EFFECT)
        register(server, self.freeze_time, annotations=EFFECT)
