"""
browser-director: operate a site, then direct a narrated demo of it.

Control a browser from the CLI or from one MCP server. The same server
spotlights elements, moves the camera, drives a cursor, and records a
voiceover. The previous import name was ``agent_browser``.
"""

from .driver import BrowserDriver
from .interactive import InteractiveRunner
from .mcp import BrowserServer, URLValidator
from .utils import (
    PathTraversalError,
    resize_screenshot_if_needed,
    sanitize_filename,
    validate_path,
    validate_path_in_sandbox,
    validate_output_dir,
)
from .version import __version__
__all__ = [
    "__version__",
    "BrowserDriver",
    "BrowserServer",
    "InteractiveRunner",
    "PathTraversalError",
    "URLValidator",
    "resize_screenshot_if_needed",
    "sanitize_filename",
    "validate_path",
    "validate_path_in_sandbox",
    "validate_output_dir",
]
