#!/usr/bin/env python3
"""Validate every catalog entry in data/.

Checks that each item carries the two fields the contributing guide requires
(the item's own ``url`` and the exact ``source`` page it was collected from),
that ``count`` matches the number of items, and that no entry is missing a
name. Run from the repo root:

    python3 scripts/validate-data.py

Exits non-zero and prints every problem it found, so it can be used as a CI
gate.
"""
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

FILES = [
    "refero-styles.json",
    "envato-award-fonts.json",
    "motion-examples.json",
    "godly.json",
    "transitions.json",
    "lusion.json",
    "landing-pages.json",
    "codrops-webgl.json",
    "design-md.json",
    "video-resources.json",
    "google-fonts.json",
    "threejs-examples.json",
    "open-icons.json",
    "showcases.json",
    "ui-patterns.json",
    "web-demos.json",
    "framework-examples.json",
    "fluent-ui.json",
    "webdx-baseline.json",
    "mdn-compat.json",
    "visual-demos.json",
]

REQUIRED_FIELDS = ("name", "url", "source")
IMPLEMENTATION_CATALOGS = {
    "ui-patterns.json", "web-demos.json", "framework-examples.json", "fluent-ui.json",
    "webdx-baseline.json", "mdn-compat.json", "visual-demos.json",
}


def validate(name):
    """Return a list of problem strings for one catalog file."""
    problems = []
    path = DATA / name
    if not path.exists():
        return [f"{name}: file is missing"]

    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as err:
        return [f"{name}: invalid JSON ({err})"]

    items = data.get("items")
    if not isinstance(items, list):
        return [f"{name}: 'items' must be a list"]

    urls = set()
    previews = set()
    for index, item in enumerate(items):
        label = item.get("name") or f"#{index}"
        for field in REQUIRED_FIELDS:
            if not item.get(field):
                problems.append(f"{name}: '{label}' is missing '{field}'")
        if name in IMPLEMENTATION_CATALOGS:
            if not item.get("attribution"):
                problems.append(f"{name}: '{label}' is missing attribution")
            try:
                date.fromisoformat(item.get("collected", ""))
            except (TypeError, ValueError):
                problems.append(f"{name}: '{label}' has an invalid collected date")
            for field in ("url", "source"):
                value = item.get(field)
                try:
                    link = urlsplit(value) if isinstance(value, str) else None
                except ValueError:
                    link = None
                if not link or link.scheme != "https" or not link.netloc:
                    problems.append(f"{name}: '{label}' needs a public HTTPS {field}")
            url = item.get("url")
            if isinstance(url, str) and url:
                if url in urls:
                    problems.append(f"{name}: '{label}' has a duplicate URL")
                urls.add(url)
        if name == "fluent-ui.json" and item.get("preview"):
            preview = (ROOT / item["preview"]).resolve()
            if (ROOT / "library/previews/fluent-ui") not in preview.parents or not preview.is_file() or not item.get("previewCaptured"):
                problems.append(f"{name}: '{label}' has an invalid rendered story preview")
        if name == "webdx-baseline.json" and item.get("baseline") not in ("limited", "newly", "widely"):
            problems.append(f"{name}: '{label}' has an invalid Baseline status")
        if name in ("webdx-baseline.json", "mdn-compat.json") and not isinstance(item.get("browserSupport"), dict):
            problems.append(f"{name}: '{label}' is missing browser support metadata")
        if name == "visual-demos.json":
            preview = item.get("preview")
            try:
                link = urlsplit(preview) if isinstance(preview, str) else None
            except ValueError:
                link = None
            if not link or link.scheme != "https" or not link.netloc or item.get("previewSource") != "publisher-thumbnail":
                problems.append(f"{name}: '{label}' needs a publisher thumbnail URL")
            elif preview in previews:
                problems.append(f"{name}: '{label}' has a duplicate thumbnail URL")
            else:
                previews.add(preview)

    count = data.get("count")
    if count is not None and count != len(items):
        problems.append(f"{name}: count is {count} but there are {len(items)} items")

    return problems


def main():
    problems = []
    for name in FILES:
        problems.extend(validate(name))

    if problems:
        print(f"{len(problems)} problem(s) found:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1

    total = sum(len(json.loads((DATA / n).read_text())["items"]) for n in FILES)
    print(f"ok: {total:,} catalog entries across {len(FILES)} files have a url and a source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
