"""Fill a public form and confirm the submitted values come back.

Uses https://httpbin.org/forms/post, which echoes the POST body. Run from
the repository root:

    python examples/recipes/form_fill.py
"""

from __future__ import annotations

import asyncio
import sys

from browser_director import BrowserServer

URL = "https://httpbin.org/forms/post"
NAME = "Ada Lovelace"
EMAIL = "ada@example.com"


async def main() -> int:
    server = BrowserServer("form-fill")
    server.configure(allow_private=False, headless=True)
    try:
        opened = await server.goto(URL)
        if not opened["success"]:
            print(opened["message"], file=sys.stderr)
            return 1
        for selector, value in (
            ("input[name=custname]", NAME),
            ("input[name=custemail]", EMAIL),
        ):
            filled = await server.fill(selector, value)
            if not filled["success"]:
                print(f"{selector}: {filled['message']}", file=sys.stderr)
                return 1
        submitted = await server.click("button")
        if not submitted["success"]:
            print(submitted["message"], file=sys.stderr)
            return 1
        await server.wait_for_load_state("domcontentloaded")
        body = await server.text("body")
        if not body["success"]:
            print(body["message"], file=sys.stderr)
            return 1
        text = body["data"]["text"]
        print(text[:500])
        if NAME not in text or EMAIL not in text:
            print("submitted values were not echoed", file=sys.stderr)
            return 1
        return 0
    finally:
        await server.stop()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
