#!/usr/bin/env python3
"""
Download images referenced by telekeymir.ru and its internal pages.

Install:
    python -m pip install requests beautifulsoup4

Run:
    python tools/download_original_site_images.py
    python tools/download_original_site_images.py --output original-site-images --max-pages 1000

The crawler stays on the configured website for HTML pages, but downloads image
assets from external CDNs when those assets are referenced by the website.
It observes robots.txt, applies a delay, and writes a CSV provenance report.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import xml.etree.ElementTree as ET
import sys
import time
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import (
    urljoin, urlparse, urlunparse, unquote, urldefrag, parse_qsl, urlencode
)
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

DEFAULT_START = "https://telekeymir.ru/"
USER_AGENT = "TelekeyMirMediaArchive/1.0 (+polite website media archival)"
IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".svg", ".bmp", ".tif", ".tiff"
}
SKIP_SCHEMES = ("data:", "blob:", "javascript:", "mailto:", "tel:")
CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.I)
SRCSET_SPLIT_RE = re.compile(r",\s+(?=(?:[^()]|\([^)]*\))+$)")


def clean_url(value: str, base: str) -> str | None:
    value = (value or "").strip().strip("'\"")
    if not value or value.startswith(SKIP_SCHEMES):
        return None
    absolute = urljoin(base, value)
    absolute, _ = urldefrag(absolute)
    parsed = urlparse(absolute)
    if parsed.scheme not in ("http", "https"):
        return None
    # Drop common tracking parameters, retain parameters used by image CDNs.
    query = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}]
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path or "/", parsed.params,
                       urlencode(query, doseq=True), ""))


def slug(value: str, fallback: str = "unknown", limit: int = 55) -> str:
    value = unquote(value or "").lower()
    value = re.sub(r"\.[a-z0-9]{2,5}$", "", value)
    value = re.sub(r"[^a-z0-9а-яё]+", "-", value, flags=re.I).strip("-")
    value = re.sub(r"-{2,}", "-", value)
    return (value[:limit].strip("-") or fallback)


def page_name(url: str) -> str:
    path = urlparse(url).path.strip("/")
    if not path:
        return "home"
    parts = [slug(p) for p in path.split("/") if p]
    if parts[-1] in {"index", "index-html"}:
        parts.pop()
    return "__".join(parts) or "home"


def nearest_block(node) -> str:
    for parent in [node, *node.parents]:
        if getattr(parent, "name", None) in {"section", "article", "figure", "main", "aside"}:
            ident = parent.get("id") or parent.get("data-section") or parent.get("aria-label")
            classes = parent.get("class") or []
            label = ident or (classes[0] if classes else parent.get("name"))
            if label:
                return slug(str(label), "content")
    for parent in [node, *node.parents]:
        if getattr(parent, "name", None) == "div":
            ident = parent.get("id")
            classes = parent.get("class") or []
            label = ident or (classes[0] if classes else None)
            if label:
                return slug(str(label), "content")
    return "page-content"


def parse_srcset(value: str) -> list[str]:
    found = []
    # Split on commas followed by a new URL; tolerate data URLs by skipping them later.
    for item in SRCSET_SPLIT_RE.split(value or ""):
        candidate = item.strip().split()
        if candidate:
            found.append(candidate[0])
    return found


class ImageCrawler:
    def __init__(self, start_url: str, output: Path, max_pages: int, delay: float,
                 timeout: int, include_subdomains: bool):
        self.start_url = clean_url(start_url, start_url)
        self.host = urlparse(self.start_url).hostname or ""
        self.output = output
        self.max_pages = max_pages
        self.delay = delay
        self.timeout = timeout
        self.include_subdomains = include_subdomains
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.visited: set[str] = set()
        self.queued: set[str] = set()
        self.image_records: list[dict] = []
        self.downloaded_by_url: dict[str, str] = {}
        self.downloaded_by_hash: dict[str, str] = {}
        self.counters = defaultdict(int)
        self.last_request = 0.0
        self.robots = RobotFileParser()
        robots_url = urljoin(self.start_url, "/robots.txt")
        try:
            response = self.session.get(robots_url, timeout=self.timeout)
            if response.ok:
                self.robots.parse(response.text.splitlines())
            else:
                self.robots = None
        except requests.RequestException:
            self.robots = None
        self.output.mkdir(parents=True, exist_ok=True)

    def allowed_host(self, url: str) -> bool:
        host = (urlparse(url).hostname or "").lower()
        root = self.host.lower()
        return host == root or (self.include_subdomains and host.endswith("." + root))

    def polite_get(self, url: str):
        wait = self.delay - (time.monotonic() - self.last_request)
        if wait > 0:
            time.sleep(wait)
        self.last_request = time.monotonic()
        return self.session.get(url, timeout=self.timeout, allow_redirects=True)

    def add_image(self, raw_url: str, page_url: str, block: str, source: str):
        image_url = clean_url(raw_url, page_url)
        if not image_url:
            return
        parsed = urlparse(image_url)
        ext = Path(parsed.path).suffix.lower()
        if ext and ext not in IMAGE_EXTENSIONS:
            return
        self.image_records.append({
            "page_url": page_url,
            "page": page_name(page_url),
            "block": block,
            "source": source,
            "image_url": image_url,
        })

    def collect_css(self, css_text: str, css_url: str, page_url: str, block: str):
        for match in CSS_URL_RE.finditer(css_text or ""):
            value = match.group(2).strip()
            if value and not value.startswith(("data:", "#")):
                absolute = clean_url(value, css_url)
                if absolute:
                    self.add_image(absolute, page_url, block, "css-background")

    def inspect_page(self, url: str, html: str):
        soup = BeautifulSoup(html, "html.parser")
        # Page links
        for a in soup.find_all("a", href=True):
            target = clean_url(a["href"], url)
            if target and self.allowed_host(target):
                path = urlparse(target).path.lower()
                if not path.endswith((".pdf", ".zip", ".mp4", ".mp3", ".doc", ".docx")):
                    if target not in self.visited and target not in self.queued:
                        self.queue.append(target)
                        self.queued.add(target)

        # Standard, lazy-loaded, responsive and social-preview image attributes.
        attrs = ("src", "data-src", "data-original", "data-lazy-src",
                 "data-original-src", "data-image", "data-url", "poster",
                 "content")
        for node in soup.find_all(True):
            block = nearest_block(node)
            for attr in attrs:
                value = node.get(attr)
                if value and (attr != "content" or node.name == "meta"):
                    if attr == "content" and node.get("property") not in {
                        "og:image", "og:image:url", "twitter:image"
                    }:
                        continue
                    self.add_image(value, url, block, attr)
            for attr in ("srcset", "data-srcset", "data-lazy-srcset"):
                if node.get(attr):
                    for value in parse_srcset(node[attr]):
                        self.add_image(value, url, block, attr)
            style = node.get("style")
            if style:
                self.collect_css(style, url, url, block)

        # JSON-LD and other embedded metadata can contain image URLs.
        for script in soup.find_all("script", type="application/ld+json"):
            for match in re.findall(r'https?://[^"\\\s<>]+', script.get_text()):
                self.add_image(match, url, "structured-data", "json-ld")

        # External stylesheets and inline style blocks.
        for link in soup.find_all("link", rel=lambda x: x and "stylesheet" in x):
            css_url = clean_url(link.get("href", ""), url)
            if css_url:
                try:
                    response = self.polite_get(css_url)
                    if response.ok:
                        self.collect_css(response.text, css_url, url, "stylesheet-" + slug(Path(urlparse(css_url).path).stem))
                except requests.RequestException as exc:
                    print(f"[WARN] CSS {css_url}: {exc}", file=sys.stderr)
        for index, style in enumerate(soup.find_all("style"), start=1):
            self.collect_css(style.get_text(), url, url, f"inline-style-{index:02d}")

    def download_one(self, record: dict):
        url = record["image_url"]
        if url in self.downloaded_by_url:
            record["saved_as"] = self.downloaded_by_url[url]
            record["status"] = "duplicate-url"
            return
        try:
            response = self.polite_get(url)
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "").split(";")[0].lower()
            if not content_type.startswith("image/"):
                record["status"] = f"skipped-not-image:{content_type or 'unknown'}"
                return
            data = response.content
            if not data:
                record["status"] = "empty"
                return
            digest = hashlib.sha256(data).hexdigest()
            if digest in self.downloaded_by_hash:
                saved = self.downloaded_by_hash[digest]
                self.downloaded_by_url[url] = saved
                record["saved_as"] = saved
                record["status"] = "duplicate-content"
                return

            path = urlparse(url).path
            original = Path(unquote(path)).name
            ext = Path(original).suffix.lower()
            if ext not in IMAGE_EXTENSIONS:
                ext = {
                    "image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
                    "image/gif": ".gif", "image/svg+xml": ".svg", "image/avif": ".avif"
                }.get(content_type, ".img")
            stem = slug(Path(original).stem if original else "image", "image", 45)
            key = (record["page"], record["block"])
            self.counters[key] += 1
            number = self.counters[key]
            filename = f"{record['page']}__{record['block']}__{number:03d}__{stem}{ext}"
            destination = self.output / filename
            suffix = 1
            while destination.exists():
                destination = self.output / f"{record['page']}__{record['block']}__{number:03d}__{stem}-{suffix}{ext}"
                suffix += 1
            destination.write_bytes(data)
            relative = str(destination)
            self.downloaded_by_url[url] = relative
            self.downloaded_by_hash[digest] = relative
            record["saved_as"] = relative
            record["sha256"] = digest
            record["bytes"] = len(data)
            record["status"] = "downloaded"
            print(f"[OK] {filename}")
        except (requests.RequestException, OSError) as exc:
            record["status"] = f"error:{type(exc).__name__}:{exc}"
            print(f"[WARN] {url}: {exc}", file=sys.stderr)

    def seed_sitemaps(self):
        """Add URLs from sitemap.xml (including sitemap indexes) to the crawl queue."""
        candidates = [urljoin(self.start_url, "/sitemap.xml"),
                      urljoin(self.start_url, "/sitemap_index.xml")]
        if self.robots:
            try:
                robots_response = self.polite_get(urljoin(self.start_url, "/robots.txt"))
                if robots_response.ok:
                    for line in robots_response.text.splitlines():
                        if line.lower().startswith("sitemap:"):
                            candidates.append(line.split(":", 1)[1].strip())
            except requests.RequestException:
                pass
        seen_maps = set()
        while candidates:
            sitemap_url = candidates.pop(0)
            if sitemap_url in seen_maps:
                continue
            seen_maps.add(sitemap_url)
            try:
                response = self.polite_get(sitemap_url)
                if not response.ok:
                    continue
                root = ET.fromstring(response.content)
                for loc in root.findall(".//{*}loc"):
                    target = clean_url(loc.text or "", sitemap_url)
                    if not target:
                        continue
                    if target.lower().endswith(".xml") and self.allowed_host(target):
                        candidates.append(target)
                    elif self.allowed_host(target) and target not in self.queued:
                        self.queue.append(target)
                        self.queued.add(target)
            except (requests.RequestException, ET.ParseError):
                continue

    def run(self):
        self.queue = deque([self.start_url])
        self.queued.add(self.start_url)
        self.seed_sitemaps()
        while self.queue and len(self.visited) < self.max_pages:
            url = self.queue.popleft()
            if url in self.visited:
                continue
            self.visited.add(url)
            if self.robots and not self.robots.can_fetch(USER_AGENT, url):
                print(f"[ROBOTS] пропущена страница: {url}")
                continue
            try:
                response = self.polite_get(url)
                if not response.ok or "text/html" not in response.headers.get("Content-Type", ""):
                    continue
                final_url = clean_url(response.url, response.url)
                if not self.allowed_host(final_url):
                    continue
                print(f"[PAGE {len(self.visited)}] {final_url}")
                self.inspect_page(final_url, response.text)
            except requests.RequestException as exc:
                print(f"[WARN] page {url}: {exc}", file=sys.stderr)

        # De-duplicate repeated references while preserving each page/block provenance.
        unique = {}
        for record in self.image_records:
            key = (record["page_url"], record["block"], record["source"], record["image_url"])
            unique[key] = record
        self.image_records = list(unique.values())
        print(f"\nНайдено ссылок на изображения: {len(self.image_records)}")
        for record in self.image_records:
            self.download_one(record)

        report = self.output / "images_manifest.csv"
        fields = ["page", "block", "source", "page_url", "image_url",
                  "saved_as", "status", "bytes", "sha256"]
        with report.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(self.image_records)

        downloaded = sum(1 for x in self.image_records if x.get("status") == "downloaded")
        failed = sum(1 for x in self.image_records if str(x.get("status", "")).startswith("error:"))
        print(f"\nГотово. Страниц просмотрено: {len(self.visited)}")
        print(f"Файлов скачано: {downloaded}; ошибок: {failed}")
        print(f"Отчёт: {report.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Архиватор изображений сайта Telekey Mir")
    parser.add_argument("--start-url", default=DEFAULT_START)
    parser.add_argument("--output", default="original-site-images")
    parser.add_argument("--max-pages", type=int, default=1500)
    parser.add_argument("--delay", type=float, default=0.6, help="пауза между запросами в секундах")
    parser.add_argument("--timeout", type=int, default=25)
    parser.add_argument("--include-subdomains", action="store_true")
    args = parser.parse_args()

    crawler = ImageCrawler(args.start_url, Path(args.output), args.max_pages,
                           args.delay, args.timeout, args.include_subdomains)
    crawler.run()


if __name__ == "__main__":
    main()

# GitHub Actions archival workflow is configured in .github/workflows/archive-original-images.yml
