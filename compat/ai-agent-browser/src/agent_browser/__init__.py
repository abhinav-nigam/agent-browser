"""Deprecated import path. Use ``browser_director``."""

from __future__ import annotations

import sys
import warnings

warnings.warn(
    "ai-agent-browser is a compatibility shim. Install browser-director and "
    "import browser_director. The agent_browser module is deprecated.",
    DeprecationWarning,
    stacklevel=2,
)
print(
    "warning: the ai-agent-browser package and `import agent_browser` are deprecated; "
    "install browser-director and import browser_director.",
    file=sys.stderr,
)

from browser_director import *  # noqa: E402,F403
from browser_director import __version__  # noqa: E402,F401
