"""Warnings for the pre-rename command names."""

from __future__ import annotations

import sys
from pathlib import Path

_LEGACY_COMMANDS = {
    "agent-browser": "browser-director",
    "agent-browser-mcp": "browser-director-mcp",
}


def warn_if_legacy_command() -> None:
    """Print a stderr warning when the process was started under an old name."""

    invoked = Path(sys.argv[0]).name
    stem = invoked.lower()
    if stem.endswith(".exe"):
        stem = stem[: -len(".exe")]
    replacement = _LEGACY_COMMANDS.get(stem)
    if replacement is None:
        return
    print(
        f"warning: `{stem}` is deprecated and will be removed in a future release; "
        f"use `{replacement}` instead.",
        file=sys.stderr,
    )
