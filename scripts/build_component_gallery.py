"""Save catalog product photos locally and build an offline component gallery."""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CATALOG = DOCS / "component_photo_catalog.md"
IMAGES = DOCS / "component_images"
GALLERY = DOCS / "component_gallery.html"
MANIFEST = IMAGES / "sources.json"

HEADING = re.compile(r"^### (\d+)\. (.+)$")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
CUSTOM = re.compile(r"^(2[4-9]|3[0-7])\. (.+)$")


def extension(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    if data[4:12] in (b"ftypavif", b"ftypavis"):
        return ".avif"
    return None


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")[:45]


def download(url: str) -> tuple[bytes, str]:
    host = urlparse(url).hostname or ""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; component-reference-gallery/1.0)",
            "Accept": "image/jpeg,image/png,image/webp,image/*;q=0.8",
            "Referer": f"https://{host}/",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as response:
        data = response.read(12_000_000 + 1)
    if len(data) > 12_000_000:
        raise ValueError("image exceeds 12 MB")
    kind = extension(data)
    if kind is None:
        raise ValueError("response is not a recognized image")
    return data, kind


def parse_entries(lines: list[str]) -> list[dict[str, str | int]]:
    result: list[dict[str, str | int]] = []
    current: dict[str, str | int] | None = None
    for line in lines:
        heading = HEADING.match(line)
        if heading:
            current = {"number": int(heading.group(1)), "title": heading.group(2)}
            result.append(current)
            continue
        if current is None:
            continue
        picture = IMAGE.search(line)
        if picture and "image_url" not in current:
            current["alt"] = picture.group(1)
            current["image_url"] = picture.group(2)
        if line.startswith("[") and "](" in line and "source_page" not in current:
            match = re.search(r"\]\((https?://[^)]+)\)", line)
            if match:
                current["source_page"] = match.group(1)
    for line in lines:
        match = CUSTOM.match(line)
        if match:
            result.append(
                {
                    "number": int(match.group(1)),
                    "title": match.group(2),
                    "alt": "Concept illustration of custom mechanical parts",
                    "image_url": "component_images/24_37_mechanical_reference.png",
                    "source_page": "",
                    "concept": "true",
                }
            )
    return sorted(result, key=lambda entry: int(entry["number"]))


def save_images(entries: list[dict[str, str | int]]) -> list[str]:
    IMAGES.mkdir(exist_ok=True)
    mechanical = DOCS / "images" / "mechanical_reference.png"
    shutil.copyfile(mechanical, IMAGES / "24_37_mechanical_reference.png")
    failures: list[str] = []
    for entry in entries:
        number = int(entry["number"])
        if 24 <= number <= 37:
            entry["local_image"] = "component_images/24_37_mechanical_reference.png"
            continue
        source = str(entry.get("image_url", ""))
        if source.startswith("component_images/"):
            entry["local_image"] = source
            continue
        if not source.startswith("https://"):
            failures.append(f"{number}: no HTTPS image URL")
            continue
        base = f"{number:02}_{slug(str(entry['title']))}"
        existing = next(IMAGES.glob(base + ".*"), None)
        if existing and existing.is_file() and extension(existing.read_bytes()):
            entry["local_image"] = f"component_images/{existing.name}"
            continue
        try:
            data, ext = download(source)
            dest = IMAGES / (base + ext)
            dest.write_bytes(data)
            entry["local_image"] = f"component_images/{dest.name}"
            print(f"saved {number:02}: {dest.name} ({len(data)} bytes)")
        except (OSError, ValueError, urllib.error.URLError) as exc:
            failures.append(f"{number}: {exc}")
    return failures


def make_gallery(entries: list[dict[str, str | int]]) -> None:
    cards = []
    for entry in entries:
        number = int(entry["number"])
        title = html.escape(str(entry["title"]))
        image_path = str(entry.get("local_image") or entry.get("image_url", ""))
        image_tag = (
            f'<a href="{html.escape(image_path, quote=True)}">'
            f'<img src="{html.escape(image_path, quote=True)}" '
            f'alt="{html.escape(str(entry.get("alt", title)), quote=True)}" loading="lazy"></a>'
            if image_path.startswith("component_images/")
            else '<div class="missing">Photo unavailable locally</div>'
        )
        source = str(entry.get("source_page", ""))
        if not source and not entry.get("concept"):
            source = str(entry.get("image_url", ""))
        source_link = (
            f'<a href="{html.escape(source, quote=True)}">Source link</a>'
            if source.startswith("https://")
            else '<span>Custom part reference illustration</span>'
        )
        note = '<small>Concept illustration</small>' if entry.get("concept") else ""
        cards.append(
            f'<article class="card"><div class="photo">{image_tag}</div>'
            f'<div class="body"><strong>{number}. {title}</strong>{note}{source_link}</div></article>'
        )
    page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Exoskeleton component gallery</title>
<style>
:root{font-family:system-ui,Segoe UI,sans-serif;color:#17212d;background:#f3f6f9}
body{max-width:1500px;margin:auto;padding:24px}
h1{margin-bottom:4px}p{line-height:1.45}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;margin-top:24px}
.card{background:white;border:1px solid #dbe2ea;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px #1020300b}
.photo{height:190px;display:grid;place-items:center;background:#fff}
.photo a{width:100%;height:100%;display:grid;place-items:center}
.photo img{max-width:100%;max-height:100%;object-fit:contain}
.body{padding:14px;display:grid;gap:8px}.body strong{font-size:14px}
.body a,.body span,.body small{font-size:12px}.body small{color:#a44900}
.missing{color:#a00000;font-size:13px}
</style></head><body>
<h1>Exoskeleton component gallery</h1>
<p>41 named components and materials. Click a photo to view the stored image.
Custom mechanical components use a shared concept illustration because their final dimensions are not designed.</p>
<div class="grid">""" + "\n".join(cards) + """</div></body></html>"""
    GALLERY.write_text(page, encoding="utf-8")


def main() -> int:
    lines = CATALOG.read_text(encoding="utf-8").splitlines()
    entries = parse_entries(lines)
    failures = save_images(entries)
    MANIFEST.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    make_gallery(entries)
    print(f"gallery: {GALLERY} ({len(entries)} entries)")
    if failures:
        print("download failures:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
