# Implementation references

The implementation collections link to public documentation, published demos, and project examples from their maintainers. The catalog stores discovery metadata and upstream attribution. The original pages, code and assets remain with their publishers.

| Collection | What it contains | Discovery sources |
|:--|:--|:--|
| [UI patterns](../data/ui-patterns.json) | ARIA behavior and examples, government service patterns, and component guides | [W3C APG patterns](https://www.w3.org/WAI/ARIA/apg/patterns/) and [examples](https://www.w3.org/WAI/ARIA/apg/example-index/) · [GOV.UK](https://design-system.service.gov.uk/) · [USWDS](https://designsystem.digital.gov/components/overview/) · [Primer](https://primer.style/product/components/) · [Radix](https://www.radix-ui.com/primitives/docs/overview/introduction) · [Base UI](https://base-ui.com/react/overview/quick-start) · [shadcn/ui](https://ui.shadcn.com/docs/components) |
| [Web platform demos](../data/web-demos.json) | CSS layout and styling, DOM interactions including view transitions, and WebGL and WebGPU examples | [MDN CSS examples](https://github.com/mdn/css-examples) · [MDN DOM examples](https://github.com/mdn/dom-examples) · [OGL](https://oframe.github.io/ogl/examples/) · [WebGPU Samples](https://webgpu.github.io/webgpu-samples/) |
| [Framework examples](../data/framework-examples.json) | Maintainer-published example projects with a README and package manifest | [Next.js examples](https://github.com/vercel/next.js/tree/canary/examples) · [Astro examples](https://github.com/withastro/astro/tree/main/examples) |

APG documents keyboard and accessibility behavior. The other UI sources illustrate how specific design systems present and implement similar patterns. Some browser demos require experimental APIs or a supported GPU. MDN, OGL, WebGPU Samples and the framework examples link to source at pinned commits. Live demos and system documentation may change after collection. See the source or example licence before reusing code.

## Storybook and browser support

| Collection | Import scope | Discovery source |
|:--|:--|:--|
| [Fluent UI Storybook](../data/fluent-ui.json) | 766 public React v9 component, compatibility, preview and motion stories. Each links to its Storybook route and demo iframe. | [Microsoft Fluent UI](https://github.com/microsoft/fluentui) · [Published index](https://storybooks.fluentui.dev/react/index.json) |
| [WebDX Baseline](../data/webdx-baseline.json) | 1,239 features with published Baseline labels and browser versions. Moved and split aliases are omitted. | [WebDX explorer](https://web-platform-dx.github.io/web-features-explorer/) · [Pinned web-features 3.49.0](https://registry.npmjs.org/web-features/-/web-features-3.49.0.tgz) |
| [MDN browser compatibility](../data/mdn-compat.json) | 10,633 distinct documented Web pages across APIs, CSS, HTML, JavaScript, SVG and other MDN Web references. Entries without a documented Web URL are omitted. | [MDN Browser Compat Data](https://github.com/mdn/browser-compat-data) · [Pinned BCD 8.1.12](https://registry.npmjs.org/@mdn/browser-compat-data/-/browser-compat-data-8.1.12.tgz) |

Support summaries show Chrome, Firefox and Safari on each card and list the available desktop and mobile browser entries in the details. A dash indicates the snapshot lacks a condensed version for that browser. On MDN cards, versions apply to the displayed compatibility key, and the linked MDN page contains additional cases and notes. WebDX feature cards link to related MDN pages when the source packages share compatibility keys.

Twenty-five Fluent stories have cropped browser stills from their own demo URLs. The [preview metadata](../data/fluent-ui-thumbnails.json) records the viewport, collection date and any interaction performed. Full Storybook demos remain hosted by Microsoft.

The thumbnail audit found near-blank opening frames on Abduction, Covid Spike and Mind Flayer. The viewer uses [later checkpoints](../data/capture-thumbnails.json) of the same routes. Akari and Digital City only yielded diagnostic screens, and Webflow's capture failed access checks. Those cards show their capture status, with the evidence links still available. Refero thumbnails use existing linked URLs and fall back to palettes when the image is unavailable. Other failed image requests fall back to a secondary image where indexed or a labeled card.

## Visual demos

The [visual demos catalog](../data/visual-demos.json) contains 522 interactive examples. Every row links to a live demo, the gallery or pinned index where it was found, and that publisher's thumbnail.

| Gallery | Entries | Scope |
|:--|--:|:--|
| [React Three Fiber](https://r3f.docs.pmnd.rs/getting-started/examples) | 142 | 3D scenes, materials, configurators and interaction examples |
| [PlayCanvas](https://playcanvas.vercel.app/) | 140 | Graphics, animation, shaders, user interfaces and other engine examples |
| [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/examples/) | 130 | Interactive maps, layers, markers, controls and data overlays |
| [Apache ECharts](https://echarts.apache.org/examples/en/index.html) | 110 | Data visualization examples across chart types |

The viewer fits the whole preview so chart axes and interface edges stay visible. Thumbnails are served by their publishers and reflect the pictured state. Demo code and assets retain their upstream terms.

Six React Three Fiber thumbnail links returned HTTP 404 during verification. The import excludes those entries and selects other demos from the same published list.

## Motion previews

The Motion collection shows publisher stills for its 526 example links. Published clips play when a pointer hovers on a card. The details drawer links to the clip for keyboard and touch users. The 90 Motion UI links retain their title cards because the separate UI gallery returned HTTP 403 during discovery. [Motion examples gallery](https://motion.dev/examples)

## Search locally

```bash
python3 scripts/query-library.py "combobox" --type ui-patterns --json
python3 scripts/query-library.py "view transitions" --type web-demos --json
python3 scripts/query-library.py "blog" --type framework-examples --json
python3 scripts/query-library.py "combobox" --type fluent-ui --json
python3 scripts/query-library.py "view transitions" --type webdx-baseline --json
python3 scripts/query-library.py "color-mix" --type mdn-compat --json
python3 scripts/query-library.py "camera" --type visual-demos --json
```

The browser viewer and local MCP server expose the same collections. Each record carries its exact discovery link, collection date and upstream attribution.

## Refresh

Review the [source policies](../data/source-policies.json) before collecting. The importer reads public documentation indexes and pinned upstream file indexes. Update pins in the importer if you want to index newer upstream examples. Check collection diffs and representative links after each refresh.

```bash
python3 scripts/collect-implementation-references.py
python3 scripts/collect-browser-references.py
node scripts/collect-visual-demos.mjs
python3 scripts/enrich-motion-previews.py
python3 scripts/build-reference-library.py
python3 scripts/build-catalog.py
python3 scripts/build-visuals.py
python3 scripts/validate-data.py
```

[Expansion research](library-expansion-research.md) records the baseline and candidates for future imports.
