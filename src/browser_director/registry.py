"""Register MCP tools with spec hints and structured output."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from mcp.types import ToolAnnotations


def _hints(
    *,
    read_only: bool,
    destructive: bool,
    idempotent: bool,
    open_world: bool,
) -> ToolAnnotations:
    return ToolAnnotations(
        read_only_hint=read_only,
        destructive_hint=destructive,
        idempotent_hint=idempotent,
        open_world_hint=open_world,
    )


# Page inspection that does not navigate or write.
READ = _hints(read_only=True, destructive=False, idempotent=True, open_world=False)
# Reads that talk to the network or another host (port probe, music search).
READ_NET = _hints(read_only=True, destructive=False, idempotent=True, open_world=True)
# Changes the page or writes a local file, without calling out to a new host.
WRITE = _hints(read_only=False, destructive=True, idempotent=False, open_world=False)
# Navigation, arbitrary JS, or a call to an external service.
WRITE_NET = _hints(read_only=False, destructive=True, idempotent=False, open_world=True)
# Visual or camera changes that are safe to repeat and do not destroy page data.
EFFECT = _hints(read_only=False, destructive=False, idempotent=True, open_world=False)


def register(
    server: Any,
    fn: Callable[..., Any],
    *,
    name: str | None = None,
    annotations: ToolAnnotations,
) -> None:
    """Register ``fn``. ``structured_output`` publishes the ToolResult schema."""

    server.tool(name=name, annotations=annotations, structured_output=True)(fn)
