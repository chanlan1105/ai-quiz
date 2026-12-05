"""
Renders SVG files to PNG with a headless Chromium browser (Edge or Chrome) for visual checks.

Usage: python preview.py figure.svg [more.svg ...] [--out DIR] [--width 1100] [--height 800]
Each PNG is written next to its SVG unless --out is given. The browser renders the SVG at its
own pixel size on a white page, so what you see is what the Markdown viewer will show.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# --- Browser discovery ----------------------------------------------------------------------

CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
NAMES = ["msedge", "google-chrome", "chromium", "chromium-browser", "chrome"]


def find_browser() -> str:
    """
    Locates a Chromium-based browser that supports headless screenshots.

    Returns
    -------
    str
        Path to the browser executable.

    Raises
    ------
    FileNotFoundError
        If no supported browser is installed.
    """
    for candidate in CANDIDATES:
        if Path(candidate).exists():
            return candidate
    for name in NAMES:
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("No Edge/Chrome/Chromium found; open the SVG in a browser instead.")


def render(svg: Path, png: Path, browser: str, width: int, height: int) -> None:
    """
    Screenshots one SVG file to PNG.

    Parameters
    ----------
    svg : Path
        Input SVG.
    png : Path
        Output PNG.
    browser : str
        Browser executable.
    width, height : int
        Viewport size in px; make it larger than the figure.

    Returns
    -------
    None
    """
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={width},{height}", f"--screenshot={png.resolve()}", svg.resolve().as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)


def main() -> int:
    """
    Parses arguments and renders every SVG given.

    Returns
    -------
    int
        Process exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("svgs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--width", type=int, default=1100)
    parser.add_argument("--height", type=int, default=800)
    args = parser.parse_args()

    browser = find_browser()
    for svg in args.svgs:
        out_dir = args.out or svg.parent
        out_dir.mkdir(parents=True, exist_ok=True)
        png = out_dir / (svg.stem + ".png")
        render(svg, png, browser, args.width, args.height)
        print(png)
    return 0


if __name__ == "__main__":
    sys.exit(main())
