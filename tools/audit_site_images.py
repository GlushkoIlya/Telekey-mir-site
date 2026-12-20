#!/usr/bin/env python3
"""Validate local site images before publishing: missing files, tiny placeholders and black frames."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
from PIL import Image, ImageStat
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = [ROOT / name for name in (
    "index.html", "about.html", "places.html", "offers.html", "team.html",
    "gallery.html", "projects.html", "parents.html", "faq.html", "contacts.html"
)]
RASTER = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
errors = []

class ImageRefs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        if tag != "img":
            return
        attrs = dict(attrs)
        src = attrs.get("src", "")
        if src and not src.startswith(("http://", "https://", "data:")):
            self.refs.append(unquote(src.split("?", 1)[0]))

refs = set()
for page in PAGES:
    parser = ImageRefs()
    parser.feed(page.read_text(encoding="utf-8"))
    for ref in parser.refs:
        if ref.startswith(("photos/", "logo/")):
            refs.add(ref)
            target = ROOT / ref
            if not target.is_file():
                errors.append(f"Missing image referenced by {page.name}: {ref}")

checked = 0
for folder in (ROOT / "photos", ROOT / "logo"):
    for path in folder.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in RASTER:
            continue
        # Original source archive is preserved in Git LFS and is not served by the website.
        # GitHub Pages checkout intentionally does not download these large LFS objects.
        if "archive-originals" in path.parts:
            continue
        try:
            with Image.open(path) as im:
                im.verify()
            with Image.open(path) as im:
                width, height = im.size
                if (ROOT / "photos") in path.parents and (width < 400 or height < 250):
                    errors.append(f"Image is too small for site use ({width}x{height}): {path.relative_to(ROOT)}")
                if (ROOT / "photos") in path.parents:
                    rgba = im.convert("RGBA")
                    alpha = rgba.getchannel("A")
                    if alpha.getextrema()[1] < 8:
                        errors.append(f"Photo is fully transparent: {path.relative_to(ROOT)}")
                    background = Image.new("RGB", rgba.size, (255, 255, 255))
                    background.paste(rgba, mask=alpha)
                    sample = background.resize((64, 64))
                    pixels = list(sample.getdata())
                    near_black = sum(1 for r, g, b in pixels if max(r, g, b) < 5) / len(pixels)
                    mean = sum(ImageStat.Stat(sample).mean) / 3
                    if near_black > 0.985 and mean < 2.0:
                        errors.append(f"Photo appears to be a black/empty frame: {path.relative_to(ROOT)}")
            checked += 1
        except Exception as exc:
            errors.append(f"Cannot decode {path.relative_to(ROOT)}: {exc}")

print(f"Checked {checked} raster images; verified {len(refs)} local image references.")
if errors:
    print("\n".join(f"ERROR: {e}" for e in errors))
    sys.exit(1)
print("Image audit passed.")
