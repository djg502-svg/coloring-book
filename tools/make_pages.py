#!/usr/bin/env python3
"""Turn the clip art in art/svg/ (and line-art images named by "src") into black-and-white coloring pages in docs/pages/.

Each drawing is rendered, then every dark pixel (and every border between two
differently colored areas) becomes an outline; all fills become white. Lines are
thickened a little so the tap-to-fill areas are closed. Needs rsvg-convert and
ImageMagick (magick). Run after changing art/pages.json, then run build.py.
Usage: make_pages.py [id ...]   (no ids = remake every page)
"""
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "pages"
OUT.mkdir(parents=True, exist_ok=True)
THUMBS = ROOT / "docs" / "thumbs"
THUMBS.mkdir(parents=True, exist_ok=True)
SIZE = 1400


def run(*args):
    subprocess.run([str(a) for a in args], check=True)


def make(page):
    dest = OUT / f"{page['id']}.png"
    if page.get("src"):
        make_from_image(page, dest)
    else:
        make_from_svg(page, dest)
    # Small copy for the home screen cards.
    run("magick", dest, "-resize", "420x420", "-strip", THUMBS / f"{page['id']}.png")


def make_from_image(page, dest):
    """A picture that is already black line art (e.g. the Gemini pages): just clean it up."""
    src = ROOT / "art" / page["src"]
    run("magick", src, "-resize", "1600x1600>", "-colorspace", "gray", "-threshold", f"{page.get('dark', 55)}%",
        # A thin frame closes off shapes the picture's edge cuts through (coral at the bottom, say).
        "-bordercolor", "black", "-border", 4,
        "-type", "bilevel", "-strip", dest)


def make_from_svg(page, dest):
    src = ROOT / "art" / "svg" / f"{page['id']}.svg"
    dark = page.get("dark", 40)
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        run("rsvg-convert", "-b", "white", "-w", SIZE, src, "-o", t / "r.png")
        chop = ["-gravity", "south", "-chop", f"0x{page['chop']}", "+gravity"] if page.get("chop") else []
        run("magick", t / "r.png", *chop, "-resize", f"{SIZE}x{SIZE}>", "-trim", "+repage",
            "-bordercolor", "white", "-border", 40, t / "r.png")
        # Outlines: dark pixels...
        run("magick", t / "r.png", "-colorspace", "gray", "-threshold", f"{dark}%", "-negate", t / "dark.png")
        # ...plus edges where one flat color meets another.
        run("magick", t / "r.png", "-blur", "0x1", "+dither", "-colors", 10, "-morphology", "Edge", "Square:1",
            "-colorspace", "gray", "-threshold", "8%", t / "edge.png")
        run("magick", t / "dark.png", t / "edge.png", "-compose", "lighten", "-composite",
            "-morphology", "Dilate", "Disk:1.5", "-negate", "-type", "bilevel", "-strip", dest)


pages = json.loads((ROOT / "art" / "pages.json").read_text())["pages"]
only = set(sys.argv[1:])  # optional: page ids to remake
for page in pages:
    if only and page["id"] not in only:
        continue
    make(page)
    print("made", page["id"], page["name"])
