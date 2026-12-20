#!/usr/bin/env python3
"""Preserve every image found in the downloaded original-site archive.

Copies source bytes unchanged, preserves relative paths, and writes a SHA-256
inventory. Usage: python tools/preserve_full_photo_archive.py --archive archive
"""
import argparse
import csv
import hashlib
import re
import shutil
from pathlib import Path

from PIL import Image

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".tif", ".tiff", ".bmp"}
SOURCE_EXTENSIONS = {".html", ".htm", ".css", ".js", ".json", ".xml"}
DEST = Path("photos/archive-originals")
MANIFEST = DEST / "MANIFEST.csv"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_texts():
    chunks = []
    for path in Path(".").rglob("*"):
        if not path.is_file() or ".git" in path.parts or "archive-originals" in path.parts or "archive" in path.parts:
            continue
        if path.suffix.lower() in SOURCE_EXTENSIONS:
            try:
                chunks.append(path.read_text(encoding="utf-8", errors="ignore").lower())
            except OSError:
                pass
    return "\n".join(chunks)


def image_info(path):
    try:
        with Image.open(path) as image:
            return image.format or path.suffix.lstrip(".").upper(), image.width, image.height
    except Exception:
        return "UNKNOWN", "", ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    archive = args.archive.resolve()
    if not archive.is_dir():
        raise SystemExit(f"Archive directory not found: {archive}")

    files = sorted(p for p in archive.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS)
    if not files:
        raise SystemExit("No image files found in downloaded archive; refusing to create an empty backup.")

    DEST.mkdir(parents=True, exist_ok=True)
    references = source_texts()
    rows = []
    copied = 0
    for source in files:
        relative = source.relative_to(archive)
        target = DEST / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and sha256(target) != sha256(source):
            raise SystemExit(f"Destination collision with different bytes: {target}")
        if not target.exists():
            shutil.copy2(source, target)
            copied += 1
        fmt, width, height = image_info(source)
        rel_lower = relative.as_posix().lower()
        basename = source.name.lower()
        used = basename in references or rel_lower in references
        rows.append([
            relative.as_posix(), target.relative_to(Path(".")).as_posix(),
            source.stat().st_size, sha256(source), fmt, width, height,
            "вероятно используется" if used else "не найдено использование (сохранён)",
        ])

    with MANIFEST.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["Исходный путь в архиве", "Путь в репозитории", "Размер, байт",
                         "SHA-256", "Формат", "Ширина", "Высота", "Использование (эвристика)"])
        writer.writerows(rows)

    print(f"IMAGE_COUNT={len(rows)}")
    print(f"NEWLY_COPIED={copied}")
    print(f"MANIFEST={MANIFEST}")
    print(f"TOTAL_BYTES={sum(row[2] for row in rows)}")
    print("Original bytes preserved; unused images retained.")
    if copied == 0 and not MANIFEST.exists():
        raise SystemExit("No manifest created.")


if __name__ == "__main__":
    main()
