"""Save a viewport screenshot of a public page.

The file is written under ./screenshots, inside the working directory.
Run from the repository root:

    python examples/recipes/screenshot_page.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from browser_director import BrowserServer

URL = "https://example.com"


async def main() -> int:
    server = BrowserServer("screenshot-page")
    server.configure(allow_private=False, headless=True)
    try:
        opened = await server.goto(URL)
        if not opened["success"]:
            print(opened["message"], file=sys.stderr)
            return 1
        shot = await server.screenshot(name="example-domain", full_page=False, quality="full")
        if not shot["success"]:
            print(shot["message"], file=sys.stderr)
            return 1
        path = Path(shot["data"]["path"])
        if not path.is_file() or path.stat().st_size < 1000:
            print(f"screenshot missing or empty: {path}", file=sys.stderr)
            return 1
        print(f"wrote {path} ({path.stat().st_size} bytes)")
        return 0
    finally:
        await server.stop()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
