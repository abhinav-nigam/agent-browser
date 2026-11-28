"""Shared tool result shape.

Tools keep returning plain dicts. Annotating them as ``ToolResult`` lets the
MCP SDK publish a structured output schema and validate the envelope when a
client calls the tool. Direct Python callers still receive the dict.
"""

from __future__ import annotations

from typing import Any, TypedDict


class ToolResult(TypedDict, total=False):
    """Envelope returned by browser-director tools.

    ``suggestions`` and ``hints`` are optional top-level extras used when a
    selector fails and the tool can offer a better one.
    """

    success: bool
    message: str
    data: dict[str, Any]
    suggestions: list[Any]
    hints: list[str]
