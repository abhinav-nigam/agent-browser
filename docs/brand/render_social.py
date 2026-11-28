"""Rasterise the 1280x640 social preview. Run from the repository root."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).with_name("social-preview.png")
WIDTH, HEIGHT = 1280, 640
INK = (15, 23, 42)
PAPER = (248, 250, 252)
MUTED = (71, 85, 105)
ACCENT = (56, 189, 248)
REGULAR = "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"
SEMIBOLD = "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf"


def mark(draw: ImageDraw.ImageDraw, origin: tuple[int, int], size: int) -> None:
    x, y = origin
    radius = int(size * 0.22)
    draw.rounded_rectangle((x, y, x + size, y + size), radius=radius, fill=INK)
    cx, cy = x + size // 2, y + size // 2
    ring = int(size * 0.27)
    draw.ellipse((cx - ring, cy - ring, cx + ring, cy + ring), outline=ACCENT, width=max(6, size // 18))
    dot = int(size * 0.065)
    draw.ellipse((cx - dot, cy - dot, cx + dot, cy + dot), fill=PAPER)
    cursor = [
        (cx + int(size * 0.22), cy + int(size * 0.18)),
        (cx + int(size * 0.42), cy + int(size * 0.32)),
        (cx + int(size * 0.28), cy + int(size * 0.34)),
        (cx + int(size * 0.25), cy + int(size * 0.48)),
    ]
    draw.polygon(cursor, fill=PAPER)


def main() -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 18, HEIGHT), fill=ACCENT)
    mark(draw, (96, 176), 288)
    title = ImageFont.truetype(SEMIBOLD, 72)
    body = ImageFont.truetype(REGULAR, 32)
    small = ImageFont.truetype(REGULAR, 22)
    draw.text((440, 210), "browser-director", font=title, fill=INK)
    draw.text((440, 310), "Operate a site, then direct the demo.", font=body, fill=INK)
    draw.text((440, 362), "Spotlight, zoom, voiceover, and cursor.", font=body, fill=MUTED)
    draw.text((440, 470), "pypi.org/project/browser-director", font=small, fill=MUTED)
    image.save(OUT, "PNG")
    if image.size != (WIDTH, HEIGHT):
        raise SystemExit(f"unexpected size {image.size}")
    print(f"wrote {OUT} {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
