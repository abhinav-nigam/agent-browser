"""Open a public page and print a short extractive summary.

No language-model key is required. The summary is the title plus the first
paragraph, with a word count. Run from the repository root:

    python examples/recipes/scrape_and_summarise.py
"""

from __future__ import annotations

import asyncio
import sys

from browser_director import BrowserServer

URL = "https://example.com"


async def main() -> int:
    server = BrowserServer("scrape-and-summarise")
    server.configure(allow_private=False, headless=True)
    try:
        opened = await server.goto(URL)
        if not opened["success"]:
            print(opened["message"], file=sys.stderr)
            return 1
        title = await server.evaluate("document.title")
        paragraph = await server.text("p")
        if not title["success"] or not paragraph["success"]:
            print(title.get("message") or paragraph.get("message"), file=sys.stderr)
            return 1
        heading = str(title["data"]["result"]).strip()
        body = (paragraph["data"].get("text") or "").strip()
        words = body.split()
        summary = body if len(words) <= 40 else " ".join(words[:40]) + "…"
        print(f"url: {URL}")
        print(f"title: {heading}")
        print(f"summary: {summary}")
        print(f"words: {len(words)}")
        if "Example Domain" not in heading:
            print("unexpected title", file=sys.stderr)
            return 1
        return 0
    finally:
        await server.stop()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
