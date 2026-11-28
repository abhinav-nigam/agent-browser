"""Record the Wikipedia narrated demo and mux the voiceover with render_demo.

This is the script behind docs/demo/browser-director-demo.mp4 (50s, 1280x720).
That file was voiced with OpenAI tts-1-hd, voice "nova". The gif next to it
is a 13.6s highlight, not a frame-for-frame copy of the full video.

MCP clients use generate_voiceover, media_duration, navigate, recording,
spotlight, and camera. This script calls the Python methods
(generate_voiceover, get_audio_duration, goto, start_recording, spotlight,
camera_zoom). generate_voiceover(provider="openai", voice="nova") reads
OPENAI_API_KEY from the environment. get_audio_duration needs mutagen:

    pip install 'browser-director[video]'

If OPENAI_API_KEY is unset, the script says so and speaks each line with
espeak-ng instead. Nothing in this file contains an API key.

Run from the repository root. Output goes to ./out unless you pass --out.
The committed demo files are not overwritten unless you point --out at
docs/demo.

    python examples/recipes/record_narrated_demo.py
"""

from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from browser_director import BrowserServer

VOICE = "nova"
GAP = 0.45
URL = "https://en.wikipedia.org/wiki/Main_Page"
PARAGRAPH = "#mw-content-text .mw-parser-output > section:first-child > p"
INFOBOX_ROW = "table.infobox tr:has-text('Developed by')"
SEGMENTS = {
    "intro": (
        "This is browser-director, an MCP server that lets an AI agent drive a real browser. "
        "And in this video, the agent is also directing its own demo."
    ),
    "search": (
        "First, it searches. The agent types into Wikipedia's search box like a person would, "
        "and a visible cursor shows exactly where it is working."
    ),
    "land": (
        "It lands on the article. Now the agent puts a spotlight on the opening paragraph, "
        "so the viewer knows where to look."
    ),
    "zoom": "Then the camera glides in for a closer read.",
    "out": "Now the camera pulls back out, and the spotlight clears.",
    "info": (
        "The cursor moves to the infobox, where a focused spotlight and an on screen note "
        "point out the key facts."
    ),
    "outro": (
        "Navigation, typing, spotlight, zoom, cursor and voiceover are all tools your agent can call. "
        "Install browser-director from PyPI, and let your agent direct its own demos."
    ),
}


def _ffprobe_duration(path: Path) -> float:
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(probe.stdout.strip())


async def _ok(label: str, result: dict) -> None:
    if not result.get("success"):
        raise SystemExit(f"{label} failed: {result.get('message')}")
    print(label, "ok")


async def _narrate(server: BrowserServer, out: Path) -> tuple[dict[str, Path], dict[str, float], str]:
    """Return per-segment paths, durations, and which engine spoke."""

    if os.environ.get("OPENAI_API_KEY"):
        print(
            "Using OpenAI tts-1-hd voice 'nova' via generate_voiceover. "
            "get_audio_duration needs mutagen: pip install 'browser-director[video]'."
        )
        paths: dict[str, Path] = {}
        durations: dict[str, float] = {}
        for key, text in SEGMENTS.items():
            spoken = await server.generate_voiceover(text, provider="openai", voice=VOICE, speed=1.0)
            await _ok(f"tts {key}", spoken)
            path = Path(spoken["data"]["path"])
            measured = await server.get_audio_duration(str(path))
            await _ok(f"duration {key}", measured)
            paths[key] = path
            durations[key] = float(measured["data"]["duration_sec"])
        return paths, durations, "openai"

    espeak = shutil.which("espeak-ng")
    if not espeak:
        raise SystemExit(
            "OPENAI_API_KEY is not set, and espeak-ng is not on PATH. "
            "Export OPENAI_API_KEY and run pip install 'browser-director[video]' "
            "for the nova voice (get_audio_duration needs mutagen), or install espeak-ng."
        )
    print(
        "OPENAI_API_KEY is not set, so generate_voiceover(provider='openai', voice='nova') "
        "was not called. Falling back to espeak-ng. For the voice on the published demo, "
        "set OPENAI_API_KEY and pip install 'browser-director[video]'."
    )
    paths = {}
    durations = {}
    cache = out / "espeak"
    cache.mkdir(parents=True, exist_ok=True)
    for key, text in SEGMENTS.items():
        path = cache / f"{key}.wav"
        subprocess.run([espeak, "-s", "150", "-v", "en-us", "-w", str(path), text], check=True)
        paths[key] = path
        durations[key] = _ffprobe_duration(path)
    return paths, durations, "espeak-ng"


def _mix(paths: dict[str, Path], starts: dict[str, float], lead: float, destination: Path) -> None:
    """Place each segment with adelay and sum them with amix."""

    command = ["ffmpeg", "-y"]
    for key in SEGMENTS:
        command += ["-i", str(paths[key])]
    filters = ""
    for index, key in enumerate(SEGMENTS):
        delay_ms = max(0, int((starts[key] + lead) * 1000))
        filters += f"[{index}:a]adelay={delay_ms}|{delay_ms}[a{index}];"
    filters += "".join(f"[a{index}]" for index in range(len(SEGMENTS)))
    filters += f"amix=inputs={len(SEGMENTS)}:normalize=0[aout]"
    command += [
        "-filter_complex",
        filters,
        "-map",
        "[aout]",
        "-c:a",
        "pcm_s16le",
        "-ar",
        "44100",
        str(destination),
    ]
    subprocess.run(command, check=True, capture_output=True)


async def _cursor_big(server: BrowserServer) -> None:
    await server.evaluate(
        "(() => { const c=document.getElementById('__agent_cursor__'); "
        "if(c){const v=c.querySelector('svg'); v.setAttribute('width','44'); "
        "v.setAttribute('height','44'); c.style.filter='drop-shadow(0 2px 4px rgba(0,0,0,.45))';} "
        "return 1 })()"
    )


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out"), help="Directory for the mixed wav and mp4")
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    # Public Wikipedia only. Do not enable private-network access.
    server = BrowserServer("launch-demo")
    server.configure(allow_private=False, headless=True)
    paths, durations, engine = await _narrate(server, out)
    print("durations", durations, "total", round(sum(durations.values()), 1), "engine", engine)

    starts: dict[str, float] = {}
    started_at: float | None = None

    async def mark(key: str) -> None:
        assert started_at is not None
        starts[key] = time.time() - started_at

    async def hold(key: str) -> None:
        assert started_at is not None
        remaining = starts[key] + durations[key] + GAP - (time.time() - started_at)
        if remaining > 0:
            await asyncio.sleep(remaining)

    video: str | None = None
    try:
        await _ok("record", await server.start_recording("launch-demo", width=1280, height=720))
        await _ok("goto", await server.goto(URL))
        await server.wait_for("#searchInput")
        await server.evaluate(
            "document.querySelectorAll('#siteNotice, .cn-banner, .mw-dismissable-notice')"
            ".forEach(e=>e.style.display='none'); 1"
        )
        await server._inject_cursor()
        await _cursor_big(server)
        await _ok("presentation", await server.set_presentation_mode(True))
        started_at = time.time()

        await mark("intro")
        await server._move_cursor_to_element("#searchInput", duration_ms=1400)
        await hold("intro")

        await mark("search")
        await server.click("#searchInput")
        await _ok("type", await server.type_human("#searchInput", "Model Context Protocol", wpm=70))
        await server.wait(500)
        await server.press("Enter")
        await server.wait_for_load_state("domcontentloaded")
        await server.wait_for("table.infobox")
        await server.evaluate(
            "document.querySelectorAll('#siteNotice, .cn-banner, .mw-dismissable-notice')"
            ".forEach(e=>e.style.display='none'); 1"
        )
        # Navigation replaced the document, so the cursor overlay is gone.
        await server._inject_cursor()
        await _cursor_big(server)
        print("url", (await server.get_url())["data"])
        await hold("search")

        await mark("land")
        await server._move_cursor_to_element(PARAGRAPH, duration_ms=1000)
        await server.wait(800)
        # Wide block: a ring, not a full-page dim.
        await _ok("spotlight", await server.spotlight(PARAGRAPH, style="ring", color="#2563eb", pulse_ms=1200))
        await hold("land")

        # No cursor moves while the camera is zoomed.
        await mark("zoom")
        await _ok("zoom", await server.camera_zoom(PARAGRAPH, level=1.45, duration_ms=2200))
        await hold("zoom")

        await mark("out")
        await server.clear_spotlight()
        await _ok("reset", await server.camera_reset(duration_ms=1800))
        await hold("out")

        await mark("info")
        await server._move_cursor_to_element(INFOBOX_ROW, duration_ms=1400)
        # Short row: ring plus dim.
        await _ok(
            "focus",
            await server.spotlight(INFOBOX_ROW, style="focus", color="#2563eb", dim_opacity=0.4, pulse_ms=1200),
        )
        await server.wait(600)
        await _ok(
            "note",
            await server.annotate(
                "Developer, release date and more, at a glance",
                target=INFOBOX_ROW,
                position="below",
                style="dark",
            ),
        )
        await server.evaluate(
            "document.querySelectorAll('.__agent_annotation__').forEach(e=>{"
            "e.style.fontSize='20px';e.style.maxWidth='460px';e.style.padding='14px 22px'}); 1"
        )
        await hold("info")
        await server.clear_spotlight()
        await server.clear_annotations()

        await mark("outro")
        await server._move_cursor_to_element("#searchInput", duration_ms=1200)
        await hold("outro")
        await server.wait(700)
        elapsed = time.time() - started_at
        stopped = await server.stop_recording()
        await _ok("stop", stopped)
        video = stopped["data"]["path"]
    finally:
        if server._recording:
            await server.stop_recording()
        await server.stop()

    if not video:
        return 1
    video_duration = _ffprobe_duration(Path(video))
    lead = video_duration - elapsed - 0.05
    print("video", video_duration, "elapsed", round(elapsed, 2), "lead", round(lead, 2))
    mix_path = out / "narration_mix.wav"
    _mix(paths, starts, lead, mix_path)
    print("starts", {key: round(value, 2) for key, value in starts.items()})
    # render_demo does not need the browser; it only runs ffmpeg.
    rendered = await server.render_demo(
        video=video,
        output=str(out / "browser-director-demo.mp4"),
        voiceover=str(mix_path),
    )
    await _ok("render", rendered)
    mp4 = out / "browser-director-demo.mp4"
    print(f"mp4: {mp4} ({mp4.stat().st_size} bytes, voice {engine})")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
