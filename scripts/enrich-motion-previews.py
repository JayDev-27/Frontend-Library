#!/usr/bin/env python3
"""Match Motion records to the publisher's public gallery thumbnails by URL."""
import argparse
import json
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
GALLERY = "https://motion.dev/examples"
CATALOG = ROOT / "data/motion-examples.json"


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.card = None
        self.previews = {}

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "a":
            url = urlsplit(urljoin(GALLERY, attrs.get("href") or ""))
            self.card = {"url": url.path.rstrip("/")} if (
                url.netloc == "motion.dev" and url.path.startswith("/examples/")
            ) else None
        if self.card and tag in {"img", "video"}:
            source = attrs.get("src") or ""
            if source.startswith("https://images.motion.dev/examples/"):
                field = "preview" if tag == "img" else "previewVideo"
                self.card.setdefault(field, source)

    def handle_endtag(self, tag):
        if tag == "a" and self.card:
            path = self.card.pop("url")
            if self.card.get("preview"):
                # Duplicate cards in the featured row use the same destination.
                # Prefer the card that also includes a thumbnail video.
                previous = self.previews.get(path)
                if not previous or "previewVideo" in self.card:
                    self.previews[path] = self.card
            self.card = None


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--collected", type=date.fromisoformat, default=date.today())
    collected = args.parse_args().collected.isoformat()
    request = Request(GALLERY, headers={"User-Agent": "Frontend-Library-reference-index/1.0"})
    with urlopen(request, timeout=40) as response:
        parser = Gallery()
        parser.feed(response.read().decode("utf-8"))
    if not parser.previews:
        raise SystemExit("Motion's gallery did not expose thumbnail cards. Catalog was kept as-is.")

    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    matches = 0
    for item in data["items"]:
        path = urlsplit(item["url"]).path.rstrip("/")
        if path not in parser.previews:
            continue
        item.update(parser.previews[path], previewSource="publisher-thumbnail", previewDiscovery=GALLERY,
                    previewCollected=collected, previewAttribution="Motion and the credited example authors")
        matches += 1
    if not matches:
        raise SystemExit("No gallery thumbnails matched the catalog. Catalog was kept as-is.")
    CATALOG.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{matches} Motion records matched publisher thumbnails")


if __name__ == "__main__":
    main()
