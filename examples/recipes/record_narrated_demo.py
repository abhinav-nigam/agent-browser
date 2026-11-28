"""Record a short narrated demo with browser-director, then mux it.

This is the recipe that produced docs/demo/browser-director-demo.mp4.
Voiceover is espeak-ng on the local machine. generate_voiceover() needs an
OpenAI or ElevenLabs key, and none is used here.

Run from the repository root:

    python examples/recipes/record_narrated_demo.py
    python examples/recipes/record_narrated_demo.py --out docs/demo
"""

from __future__ import annotations

import argparse
import asyncio
import shutil
import subprocess
import sys
from pathlib import Path

from browser_director import BrowserServer

URL = "https://example.com"
NARRATION = (
    "This is browser-director, recorded by browser-director. "
    "The same server that clicks and reads a page can direct a short demo. "
    "I am on a public page, Example Domain. "
    "A spotlight sits on the first paragraph, then the camera zooms in. "
    "The cursor moves to the learn more link. "
    "I pull the camera back. "
    "This voice is espeak-ng on the machine, because no cloud speech key is set. "
    "The file was mixed with render demo."
)


def _require(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        raise SystemExit(f"{tool} is not on PATH")
    return path


def _narrate(destination: Path) -> float:
    espeak = _require("espeak-ng")
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [espeak, "-s", "132", "-v", "en-us", "-w", str(destination), NARRATION],
        check=True,
    )
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(destination),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(probe.stdout.strip())


def _gif(mp4: Path, gif: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(mp4),
            "-vf",
            "fps=6,scale=560:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=48[p];[s1][p]paletteuse",
            "-loop",
            "0",
            str(gif),
        ],
        check=True,
        capture_output=True,
    )


async def _step(label: str, result: dict) -> None:
    if not result.get("success"):
        raise SystemExit(f"{label} failed: {result.get('message')}")
    print(f"{label}: {result.get('message', 'ok')}")


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("docs/demo"),
        help="Directory for the mp4, gif, and narration wav",
    )
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    narration = out / "narration.wav"
    duration = _narrate(narration)
    print(f"narration: {duration:.1f}s ({narration})")
    if not 25 <= duration <= 70:
        print(f"narration length {duration:.1f}s is outside 25-70s", file=sys.stderr)
        return 1

    server = BrowserServer("narrated-demo")
    server.configure(allow_private=False, headless=True)
    try:
        await _step("record", await server.start_recording("browser-director-demo", width=1280, height=720))
        await _step("open", await server.goto(URL))
        await server._inject_cursor()
        await _step("presentation", await server.set_presentation_mode(True))
        await server.wait(1200)
        await _step("spotlight", await server.spotlight("p", style="focus", color="#2563eb"))
        await _step("zoom", await server.camera_zoom("p", level=1.35, duration_ms=900))
        await server.wait(3200)
        await server._move_cursor_to_element("a", duration_ms=700)
        await _step("note", await server.annotate("Learn more", target="a", position="below", style="dark"))
        await server.wait(2800)
        await _step("reset", await server.camera_reset(duration_ms=800))
        await server.clear_spotlight()
        await server.wait(1800)
        await server._move_cursor_to_element("p", duration_ms=600)
        # Hold long enough that the recording outlasts the narration.
        # render_demo uses -shortest, so the muxed file matches the voice.
        await server.wait(int((duration - 8) * 1000))
        stopped = await server.stop_recording()
        await _step("stop", stopped)
        video = stopped["data"]["path"]
        rendered = await server.render_demo(
            video=video,
            output=str(out / "browser-director-demo.mp4"),
            voiceover=str(narration),
        )
        await _step("render", rendered)
    finally:
        if server._recording:
            await server.stop_recording()
        await server.stop()

    mp4 = out / "browser-director-demo.mp4"
    gif = out / "browser-director-demo.gif"
    _gif(mp4, gif)
    print(f"mp4: {mp4} ({mp4.stat().st_size} bytes)")
    print(f"gif: {gif} ({gif.stat().st_size} bytes)")
    if mp4.stat().st_size > 10 * 1024 * 1024:
        print("mp4 is over 10 MB", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
