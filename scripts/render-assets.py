#!/usr/bin/env python3
"""Render the CrowOS PNG assets from SVG sources and simple drawing code.

PNGs are build products: the repository keeps SVG sources and this script.
Run it before staging the profile (scripts/build-iso.sh and CI do this).

Requirements:
  - pip:    resvg-py (or rsvg-convert on PATH) and pillow
  - Arch:   librsvg (rsvg-convert) and python-pillow
  - Debian: librsvg2-bin and python3-pil

Usage: python3 scripts/render-assets.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def render_svg(svg: Path, png: Path, width: int, height: int) -> None:
    png.parent.mkdir(parents=True, exist_ok=True)
    try:
        import resvg_py  # type: ignore

        data = resvg_py.svg_to_bytes(
            svg_path=str(svg), width=width, height=height
        )
        png.write_bytes(bytes(data))
        return
    except Exception:
        pass

    if shutil.which("rsvg-convert"):
        subprocess.run(
            [
                "rsvg-convert",
                "--width", str(width),
                "--height", str(height),
                "--output", str(png),
                str(svg),
            ],
            check=True,
        )
        return

    sys.exit(
        "No SVG renderer found. Install resvg-py (pip) or rsvg-convert."
    )


def render_grub_pixmaps() -> None:
    """9-slice pixmaps for the GRUB menu, selection bar and terminal box."""
    from PIL import Image, ImageDraw

    out = ROOT / "branding/grub/pixmaps"
    out.mkdir(parents=True, exist_ok=True)

    def slices(prefix: str, fill: tuple[int, int, int, int], radius: int) -> None:
        w = h = 24

        def tile(which: str) -> Image.Image:
            if which == "c":
                img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                ImageDraw.Draw(img).rectangle((0, 0, w, h), fill=fill)
                return img
            big = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
            ImageDraw.Draw(big).rounded_rectangle(
                (0, 0, w * 3 - 1, h * 3 - 1), radius=radius, fill=fill
            )
            boxes = {
                "nw": (0, 0, w, h),
                "n": (w, 0, w * 2, h),
                "ne": (w * 2, 0, w * 3, h),
                "w": (0, h, w, h * 2),
                "e": (w * 2, h, w * 3, h * 2),
                "sw": (0, h * 2, w, h * 3),
                "s": (w, h * 2, w * 2, h * 3),
                "se": (w * 2, h * 2, w * 3, h * 3),
            }
            return big.crop(boxes[which])

        for which in ["c", "n", "s", "e", "w", "nw", "ne", "sw", "se"]:
            tile(which).save(out / f"{prefix}_{which}.png")

    slices("menu", (10, 18, 34, 235), 12)
    slices("select", (79, 140, 255, 255), 10)
    slices("terminal", (7, 12, 24, 235), 8)


def render_plymouth_parts() -> None:
    """Ring and progress-bar images used by the Plymouth script theme."""
    from PIL import Image, ImageDraw, ImageFilter

    out = ROOT / "branding/plymouth"
    out.mkdir(parents=True, exist_ok=True)

    size = 220
    ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse(
        (20, 20, size - 20, size - 20), outline=(79, 140, 255, 255), width=8
    )
    ring = ring.filter(ImageFilter.GaussianBlur(6))
    ring.save(out / "ring.png")

    bw, bh = 360, 6
    bar_bg = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(bar_bg).rounded_rectangle(
        (0, 0, bw - 1, bh - 1), radius=3, fill=(26, 43, 74, 220)
    )
    bar_bg.save(out / "bar_bg.png")

    bar_fill = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(bar_fill).rounded_rectangle(
        (0, 0, bw - 1, bh - 1), radius=3, fill=(79, 140, 255, 255)
    )
    bar_fill.save(out / "bar_fill.png")


def render_svg_assets() -> None:
    assets = [
        # (svg source, png output, width, height)
        ("branding/logo/crowos-logo.svg", "branding/logo/crowos-logo.png", 1024, 1024),
        ("branding/logo/crowos-logo.svg", "branding/logo/crowos-logo-256.png", 256, 256),
        ("branding/logo/crowos-logo.svg", "branding/logo/crowos-logo-64.png", 64, 64),
        ("branding/logo/crowos-mark.svg", "branding/logo/crowos-mark.png", 512, 512),
        (
            "branding/wallpaper/crowos-wallpaper-dark.svg",
            "branding/wallpaper/crowos-wallpaper-dark.png",
            1920,
            1080,
        ),
        (
            "branding/wallpaper/crowos-wallpaper-light.svg",
            "branding/wallpaper/crowos-wallpaper-light.png",
            1920,
            1080,
        ),
        ("branding/grub/background.svg", "branding/grub/background.png", 1920, 1080),
        ("branding/syslinux/splash.svg", "branding/syslinux/splash.png", 640, 480),
    ]
    for src, dst, w, h in assets:
        svg = ROOT / src
        png = ROOT / dst
        if not svg.exists():
            sys.exit(f"Missing SVG source: {src}")
        render_svg(svg, png, w, h)
        print(f"rendered {dst} ({w}x{h})")


def main() -> None:
    render_svg_assets()
    try:
        render_grub_pixmaps()
        print("rendered branding/grub/pixmaps/*.png")
        render_plymouth_parts()
        print("rendered branding/plymouth/*.png")
    except ImportError:
        sys.exit("Pillow is required for GRUB/Plymouth images: install pillow")


if __name__ == "__main__":
    main()
