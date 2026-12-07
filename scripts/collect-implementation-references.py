#!/usr/bin/env python3
"""Refresh the linked UI patterns, web demos, and framework examples.

    python3 scripts/collect-implementation-references.py --collected 2026-12-07
"""
import argparse
import json
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urljoin, urlsplit
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parent.parent / "data"
USER_AGENT = "Frontend-Library-reference-index/1.0"

# Link targets come from these public indexes or documentation sidebars. Match
# only the canonical routes for the specific collection being imported.
UI_INDEXES = (
    ("W3C WAI APG", "W3C Web Accessibility Initiative",
     "https://www.w3.org/WAI/ARIA/apg/patterns/", r"/WAI/ARIA/apg/patterns/[\w-]+/", "accessibility-pattern"),
    ("W3C WAI APG", "W3C Web Accessibility Initiative",
     "https://www.w3.org/WAI/ARIA/apg/example-index/", r"/WAI/ARIA/apg/patterns/[\w-]+/examples/[^/]+/?", "accessibility-example"),
    ("GOV.UK Design System", "Government Digital Service",
     "https://design-system.service.gov.uk/components/", r"/components/[\w-]+/", "component-guide"),
    ("GOV.UK Design System", "Government Digital Service",
     "https://design-system.service.gov.uk/patterns/", r"/patterns/[\w-]+/", "task-pattern"),
    ("USWDS", "U.S. General Services Administration",
     "https://designsystem.digital.gov/components/overview/", r"/components/(?!(?:overview|status|attributes)/)[\w-]+/", "component-guide"),
    ("GitHub Primer", "GitHub Primer contributors",
     "https://primer.style/product/components/", r"/product/components/[\w-]+/", "component-guide"),
    ("GitHub Primer", "GitHub Primer contributors",
     "https://primer.style/product/ui-patterns/", r"/product/ui-patterns/[\w-]+/", "ui-pattern"),
    ("GitHub Primer", "GitHub Primer contributors",
     "https://primer.style/product/scenario-patterns/", r"/product/scenario-patterns/[\w-]+/", "task-pattern"),
    ("Radix Primitives", "WorkOS and Radix contributors",
     "https://www.radix-ui.com/primitives/docs/overview/introduction", r"/primitives/docs/components/[\w-]+", "component-guide"),
    ("Base UI", "Base UI contributors",
     "https://base-ui.com/react/overview/quick-start", r"/react/components/[\w-]+", "component-guide"),
    ("shadcn/ui", "shadcn/ui contributors",
     "https://ui.shadcn.com/docs/components", r"/docs/components/base/[\w-]+", "component-guide"),
)
# The component sidebar still links to the previous typography guide URL.
CANONICAL_UI_URLS = {
    "https://ui.shadcn.com/docs/components/base/typography": "https://ui.shadcn.com/docs/typeset",
}

CSS_SKIP = {"editable-samples", "editable-samples-2", "tools"}
DOM_TOPICS = {
    "canvas", "css-carousels", "css-custom-functions", "css-painting", "css-progress",
    "css-typed-arithmetic", "document-picture-in-picture", "drag-and-drop", "fullscreen-api",
    "html-in-canvas", "htmldialogelement-basic", "insert-adjacent", "interest-invokers",
    "local-font-access", "matchmedia", "mediaquerylist", "navigation-api", "pointer-lock",
    "pointerevents", "popover-api", "resize-event", "resize-observer", "scroll-promises",
    "scrolltooptions", "shadow-dom", "touchevents", "view-transitions", "viewport-segments-api",
    "visual-viewport-api", "web-animations-api", "webgl-examples", "webgpu-compute-demo",
    "webgpu-render-demo", "webxr",
}


def get(url):
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=40) as response:
        return response.read().decode("utf-8")


class Anchors(HTMLParser):
    """Collect only link targets and their visible text."""

    def __init__(self, html):
        super().__init__()
        self.links = []
        self.href = None
        self.label = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.label = []

    def handle_data(self, data):
        if self.href is not None:
            self.label.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            name = " ".join("".join(self.label).split())
            if name:
                self.links.append((self.href, name))
            self.href = None


def tree(repo, ref, folder=None):
    base = f"https://api.github.com/repos/{repo}/git/trees"
    if folder:
        listing = json.loads(get(f"{base}/{ref}"))["tree"]
        ref = next(entry["sha"] for entry in listing if entry["type"] == "tree" and entry["path"] == folder)
    source = f"{base}/{ref}?recursive=1"
    result = json.loads(get(source))
    if result.get("truncated"):
        raise ValueError(f"Incomplete file tree from {source}")
    return source, {entry["path"] for entry in result["tree"] if entry["type"] == "blob"}


def label(slug):
    words = re.sub(r"([a-z\d])([A-Z])", r"\1 \2", slug).replace("-", " ").replace("_", " ")
    for shorthand, standard in (("css", "CSS"), ("webgl", "WebGL"), ("webgpu", "WebGPU"),
                                ("gltf", "glTF"), ("api", "API"), ("dom", "DOM"), ("ui", "UI"),
                                ("mdx", "MDX"), ("ssr", "SSR"), ("svg", "SVG")):
        words = re.sub(rf"\b{shorthand}\b", standard, words, flags=re.IGNORECASE)
    return words[:1].upper() + words[1:]


def item(name, url, source, platform, attribution, kind, category, **extra):
    return {
        "name": name, "url": url, "source": source, "platform": platform,
        "attribution": attribution, "kind": kind, "category": category, **extra,
    }


def ui_patterns():
    for platform, attribution, source, pattern, kind in UI_INDEXES:
        seen = set()
        for href, name in Anchors(get(source)).links:
            url = urljoin(source, href)
            parts = urlsplit(url)
            if parts.netloc != urlsplit(source).netloc or not re.fullmatch(pattern, parts.path):
                continue
            canonical = parts._replace(query="", fragment="").geturl()
            canonical = CANONICAL_UI_URLS.get(canonical, canonical)
            if canonical in seen:
                continue
            seen.add(canonical)
            # The nav sometimes appends a status badge to a component's name.
            tags = ["preview"] if name.endswith("Preview") else []
            name = re.sub(r"(?<=\w)(?:Preview|New)$", "", name).removesuffix(" (current)")
            if name.lower() in {"components", "patterns", "component list"}:
                name = label(parts.path.rstrip("/").rsplit("/", 1)[-1])
            yield item(name, canonical, source, platform, attribution, kind, label(kind), tags=tags)
        if not seen:
            raise ValueError(f"No matching references from {source}")


def mdn_demos(repo, commit):
    source, paths = tree(f"mdn/{repo}", commit)
    for raw_path in sorted(paths):
        path = PurePosixPath(raw_path)
        topic = path.parts[0]
        if path.suffix != ".html" or len(path.parts) < 2:
            continue
        if repo == "css-examples" and topic in CSS_SKIP:
            continue
        if repo == "dom-examples" and topic not in DOM_TOPICS:
            continue
        if re.search(r"(^|[-_])(starter|starting|start|blank|template)([-_]|$)", path.stem):
            continue
        name = label(path.stem)
        if path.stem == "index":
            name = label(path.parent.name)
        elif re.fullmatch(r"(?:example|demo|sample)?[-_]?\d+", path.stem):
            name = f"{label(path.parent.name)} · {name}"
        category = label(topic)
        if topic == "learn" and len(path.parts) > 2:
            category = label(path.parts[1])
        kind = "css-example" if repo == "css-examples" else "browser-api-example"
        encoded_path = quote(raw_path)
        yield item(name, f"https://mdn.github.io/{repo}/{encoded_path}", source,
                   "MDN CSS" if repo == "css-examples" else "MDN Web APIs",
                   "MDN Web Docs contributors", kind, category,
                   code=f"https://github.com/mdn/{repo}/blob/{commit}/{encoded_path}",
                   license="CC0-1.0 (upstream repository)", upstreamCommit=commit,
                   tags=[label(part) for part in path.parts[:-1]])


def raw_file(repo, commit, path):
    source = f"https://raw.githubusercontent.com/{repo}/{commit}/{path}"
    return source, get(source)


def web_demos():
    yield from mdn_demos("css-examples", "65b08d2236b304d50d28a807a48c35f6889d902d")
    yield from mdn_demos("dom-examples", "a76d323647e0a047f459ee0f5bdb754eeca7a2be")

    commit = "385ce65c352c70734a36dc98c787fdd1d30ddb3b"
    source, html = raw_file("oframe/ogl", commit, "examples/index.html")
    for href, name in Anchors(html).links:
        if re.fullmatch(r"[\w-]+\.html", href):
            yield item(name, f"https://oframe.github.io/ogl/examples/{href}", source,
                       "OGL", "OGL contributors", "webgl-example", "WebGL",
                       upstreamCommit=commit, license="Unlicense (upstream repository)",
                       code=f"https://github.com/oframe/ogl/blob/{commit}/examples/{href}")

    commit = "e040ec1a20dbbe01afed30c812e825b2639cfe5b"
    source, samples = raw_file("webgpu/webgpu-samples", commit, "src/samples.ts")
    folders = dict(re.findall(r"(?m)^import (\w+) from '\.\./sample/([\w-]+)/meta';", samples))
    for category, members in re.findall(r"title: '([^']+)',\s*description:.*?samples: \{([^}]+)\}", samples, re.S):
        if category == "External Samples":
            continue
        for member in members.split(","):
            member = member.strip()
            if not member:
                continue
            slug = member.rsplit(":", 1)[-1].strip()
            folder = folders[slug]
            yield item(label(slug), f"https://webgpu.github.io/webgpu-samples/?sample={folder}", source,
                       "WebGPU Samples", "WebGPU Samples contributors", "webgpu-example", category,
                       upstreamCommit=commit, license="BSD-3-Clause (upstream repository)",
                       code=f"https://github.com/webgpu/webgpu-samples/tree/{commit}/sample/{folder}")


def framework_examples():
    for repo, commit, platform, attribution in (
        ("vercel/next.js", "ec8512f66be98c219048893806149392ea019862", "Next.js", "Vercel and Next.js contributors"),
        ("withastro/astro", "8435a9f444e1b51ef6ec05100548ebe638cb842f", "Astro", "Astro contributors"),
    ):
        source, paths = tree(repo, commit, "examples")
        for path in sorted(paths):
            if not re.fullmatch(r"[\w-]+/README\.md", path, re.IGNORECASE):
                continue
            slug = path.split("/")[0]
            if slug.startswith("reproduction-template") or f"{slug}/package.json" not in paths:
                continue
            url = f"https://github.com/{repo}/tree/{commit}/examples/{slug}"
            yield item(label(slug), url, source, platform, attribution, "framework-example",
                       platform, upstreamCommit=commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collected", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    catalogs = {}
    for filename, collect in (
        ("ui-patterns.json", ui_patterns),
        ("web-demos.json", web_demos),
        ("framework-examples.json", framework_examples),
    ):
        rows = sorted(collect(), key=lambda row: (row["platform"], row["category"], row["name"].casefold(), row["url"]))
        if not rows or len({row["url"] for row in rows}) != len(rows):
            raise ValueError(f"Missing or duplicate entries in {filename}")
        collected = args.collected.isoformat()
        catalogs[filename] = {
            "collected": collected, "count": len(rows),
            "items": [{**row, "collected": collected} for row in rows],
        }
    for filename, catalog in catalogs.items():
        (DATA / filename).write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{filename}: {catalog['count']:,}")


if __name__ == "__main__":
    main()
