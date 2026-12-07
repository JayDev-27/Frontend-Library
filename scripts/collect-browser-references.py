#!/usr/bin/env python3
"""Index public Fluent UI stories and versioned WebDX and MDN compatibility data."""
import argparse
import hashlib
import html
import io
import json
import re
import tarfile
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parent.parent / "data"
FLUENT = "https://storybooks.fluentui.dev/react/"
WEB_FEATURES = "3.49.0"
BCD = "8.1.12"
WEB_FEATURES_SOURCE = f"https://registry.npmjs.org/web-features/-/web-features-{WEB_FEATURES}.tgz"
BCD_SOURCE = f"https://registry.npmjs.org/@mdn/browser-compat-data/-/browser-compat-data-{BCD}.tgz"
EXPLORER = "https://web-platform-dx.github.io/web-features-explorer/features/"
ENGINES = ("chrome", "chrome_android", "edge", "firefox", "firefox_android", "safari", "safari_ios")
FLUENT_SECTIONS = {"Components", "Compat Components", "Preview Components", "Motion"}
MDN_SECTIONS = {
    "api": "Web API", "css": "CSS", "html": "HTML", "http": "HTTP", "javascript": "JavaScript",
    "manifests": "Web app manifests", "mathml": "MathML", "mediatypes": "Media types", "svg": "SVG",
    "webassembly": "WebAssembly", "webdriver": "WebDriver", "webextensions": "WebExtensions",
}


def fetch(url):
    request = Request(url, headers={"User-Agent": "Frontend-Library-reference-index/1.0"})
    with urlopen(request, timeout=45) as response:
        return response.read()


def package_data(url):
    with tarfile.open(fileobj=io.BytesIO(fetch(url)), mode="r:gz") as archive:
        with archive.extractfile("package/data.json") as handle:
            return json.load(handle)


def fluent_stories():
    source = FLUENT + "index.json"
    raw = fetch(source)
    index = json.loads(raw)
    thumbnails = DATA / "fluent-ui-thumbnails.json"
    previews = json.loads(thumbnails.read_text()) if thumbnails.is_file() else {"items": {}}
    rows = []
    for entry in index["entries"].values():
        category, _, title = entry["title"].partition("/")
        if entry["type"] != "story" or category not in FLUENT_SECTIONS:
            continue
        ident = quote(entry["id"], safe="-")
        component = title.replace("/", " / ")
        row = {
            "id": f"fluent-{entry['id']}", "name": f"{component} · {entry['name']}",
            "url": f"{FLUENT}?path=/story/{ident}", "source": source,
            "demo": f"{FLUENT}iframe.html?id={ident}&viewMode=story",
            "platform": "Fluent UI React v9", "attribution": "Microsoft and Fluent UI contributors",
            "kind": "storybook-example", "category": category,
            "component": component, "story": entry["name"],
        }
        preview = previews["items"].get(row["id"])
        if preview and preview["url"] == row["demo"]:
            row.update(preview=preview["file"], previewSource="rendered-story",
                       previewCaptured=previews["collected"], previewAction=preview.get("action"))
        rows.append(row)
    return rows, {"source": source, "indexSha256": hashlib.sha256(raw).hexdigest()}


def compat_entries(node, path=()):
    if "__compat" in node:
        yield path, node["__compat"]
    for key, value in node.items():
        if key != "__compat" and isinstance(value, dict):
            yield from compat_entries(value, (*path, key))


def mdn_url(value):
    url = urlsplit(value)
    if url.scheme != "https" or url.netloc != "developer.mozilla.org":
        return None
    path = url.path.rstrip("/")
    if path.startswith("/docs/"):
        path = "/en-US" + path
    if not path.startswith("/en-US/docs/Web/"):
        return None
    # Some compatibility entries point to values or options on the same page.
    return urlunsplit(("https", url.netloc, path, "", ""))


def version_label(statements):
    if isinstance(statements, dict):
        statements = [statements]
    if not isinstance(statements, list):
        return None
    current = [s for s in statements if not s.get("version_removed") and s.get("version_added")]
    if not current:
        if any(s.get("version_removed") for s in statements):
            return "Removed"
        return "No" if any(s.get("version_added") is False for s in statements) else None
    restrictions = ("flags", "prefix", "alternative_name", "partial_implementation")
    statement = min(current, key=lambda s: sum(bool(s.get(key)) for key in restrictions))
    added = statement["version_added"]
    qualifiers = [label for key, label in zip(restrictions, ("Flag", "Prefix", "Alias", "Partial")) if statement.get(key)]
    return " · ".join(["Yes" if added is True else str(added), *qualifiers])


def mdn_compatibility(data):
    pages = {}
    by_key = {}
    for section in MDN_SECTIONS:
        for keys, entry in compat_entries(data.get(section, {}), (section,)):
            raw = entry.get("mdn_url", "")
            url = mdn_url(raw) if raw else None
            if not url:
                continue
            key = ".".join(keys)
            by_key[key] = url
            rank = (bool(urlsplit(raw).fragment), len(keys), key)
            if url not in pages or rank < pages[url][0]:
                pages[url] = (rank, keys, entry)
    rows = []
    for url, (_, keys, entry) in pages.items():
        source_data = entry.get("support", {})
        support = {
            browser: value for browser in ENGINES
            if (value := version_label(source_data.get(browser))) is not None
        }
        name = html.unescape(re.sub(r"<[^>]*>", "", entry.get("description") or "")).strip()
        spec = entry.get("spec_url", [])
        rows.append({
            "name": name or ".".join(keys[1:]), "url": url, "source": BCD_SOURCE,
            "platform": "MDN Browser Compat Data", "attribution": "MDN Browser Compat Data contributors",
            "kind": "browser-compatibility", "category": MDN_SECTIONS[keys[0]],
            "compatKey": ".".join(keys), "browserSupport": support,
            "spec": [spec] if isinstance(spec, str) else spec,
            "tags": [key for key, present in entry.get("status", {}).items() if present],
        })
    return rows, by_key


def webdx_features(data, mdn_by_key):
    rows = []
    for ident, entry in data["features"].items():
        if entry["kind"] != "feature":
            continue
        status = entry["status"]
        baseline = {False: "limited", "low": "newly", "high": "widely"}[status["baseline"]]
        keys = sorted(entry.get("compat_features", []), key=lambda key: (key.count("."), key))
        mdn_links = list(dict.fromkeys(mdn_by_key[key] for key in keys if key in mdn_by_key))
        rows.append({
            "id": f"webdx-{ident}", "name": entry["name"], "url": f"{EXPLORER}{quote(ident)}/",
            "source": WEB_FEATURES_SOURCE, "attribution": "W3C WebDX Community Group",
            "platform": "WebDX Baseline", "kind": "baseline-feature",
            "category": "Web feature",
            "description": entry.get("description", ""),
            "groups": [data["groups"][group]["name"] for group in entry.get("group", []) if group in data["groups"]],
            "baseline": baseline, "baselineSince": status.get(f"baseline_{status['baseline']}_date"),
            "browserSupport": {browser: status["support"][browser] for browser in ENGINES if browser in status.get("support", {})},
            "spec": entry.get("spec", []),
            "mdn": mdn_links[:4],
        })
    return rows


def write_catalog(filename, rows, collected, **metadata):
    rows.sort(key=lambda row: (row["category"], row["name"].casefold(), row["url"]))
    if not rows or len({row["url"] for row in rows}) != len(rows):
        raise ValueError(f"Missing or duplicate entries in {filename}")
    head = json.dumps({**metadata, "collected": collected, "count": len(rows)}, indent=2).removesuffix("\n}")
    records = ",\n".join("    " + json.dumps({**row, "collected": collected}, ensure_ascii=False, separators=(",", ":"))
                         for row in rows)
    (DATA / filename).write_text(f'{head},\n  "items": [\n{records}\n  ]\n}}\n', encoding="utf-8")
    print(f"{filename}: {len(rows):,}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collected", type=date.fromisoformat, default=date.today())
    collected = parser.parse_args().collected.isoformat()
    stories, fluent_meta = fluent_stories()
    bcd = package_data(BCD_SOURCE)
    compatibility, mdn_by_key = mdn_compatibility(bcd)
    features = webdx_features(package_data(WEB_FEATURES_SOURCE), mdn_by_key)
    write_catalog("fluent-ui.json", stories, collected, **fluent_meta)
    write_catalog("webdx-baseline.json", features, collected, source=WEB_FEATURES_SOURCE, version=WEB_FEATURES,
                  license="Apache-2.0")
    write_catalog("mdn-compat.json", compatibility, collected, source=BCD_SOURCE, version=BCD,
                  snapshot=bcd["__meta"]["timestamp"], license="CC0-1.0")


if __name__ == "__main__":
    main()
