#!/usr/bin/env python3
"""Turn the clip art in art/svg/ into black-and-white coloring pages in docs/pages/.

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
    src = ROOT / "art" / "svg" / f"{page['id']}.svg"
    dest = OUT / f"{page['id']}.png"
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
    # Small copy for the home screen cards.
    run("magick", dest, "-resize", "420x420", "-strip", THUMBS / f"{page['id']}.png")


pages = json.loads((ROOT / "art" / "pages.json").read_text())["pages"]
only = set(sys.argv[1:])  # optional: page ids to remake
for page in pages:
    if only and page["id"] not in only:
        continue
    make(page)
    print("made", page["id"], page["name"])
