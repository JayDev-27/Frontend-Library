<div align="center">

# 🎬 Animation snippets

Nineteen small, dependency-free UI animations you can copy straight into a project.<br>
Original MIT-licensed code written for Frontend Library. Each one is our own take on a pattern from the catalogs.

<sub>Open any <code>index.html</code> in a browser to see the demo · all respect <code>prefers-reduced-motion</code> · <a href="../../README.md">← Back to library</a></sub>

</div>

## Liquid glass

Real refraction with no libraries: each control draws a small refraction map into a canvas, and an SVG `feDisplacementMap` bends whatever sits behind it through `backdrop-filter`. Positions move on a tiny spring. Chromium shows the full refraction; Safari and Firefox get frosted glass. Inspired by the look of [Liquid Glass UI](https://liquidglass.onemorethink.dev/) (MIT); no code from it is used.

<table>
  <tr>
    <td align="center" width="50%"><a href="glass-lens/"><img src="../../.github/assets/glass/glass-lens.webp" width="100%" alt="Liquid lens demo"></a><br><b>Liquid lens</b></td>
    <td align="center" width="50%"><a href="glass-switch/"><img src="../../.github/assets/glass/glass-switch.webp" width="100%" alt="Glass switch demo"></a><br><b>Glass switch</b></td>
  </tr>
  <tr>
    <td align="center" width="50%"><a href="glass-tabs/"><img src="../../.github/assets/glass/glass-tabs.webp" width="100%" alt="Glass tabs demo"></a><br><b>Glass tabs</b></td>
    <td align="center" width="50%"><a href="glass-slider/"><img src="../../.github/assets/glass/glass-slider.webp" width="100%" alt="Glass slider demo"></a><br><b>Glass slider</b></td>
  </tr>
  <tr>
    <td align="center" width="50%"><a href="glass-slide-confirm/"><img src="../../.github/assets/glass/glass-slide-confirm.webp" width="100%" alt="Slide to confirm demo"></a><br><b>Slide to confirm</b></td>
    <td align="center" width="50%"><a href="glass-dock/"><img src="../../.github/assets/glass/glass-dock.webp" width="100%" alt="Glass dock demo"></a><br><b>Glass dock</b></td>
  </tr>
</table>

## Motion

<table>
  <tr>
    <td align="center" width="50%"><a href="number-pop-in/"><img src="../../.github/assets/gifs/number-pop-in.gif" width="100%" alt="Digits rolling on a 3D drum with a springy bounce"></a><br><b>Number pop-in</b> · CSS + 30 lines JS</td>
    <td align="center" width="50%"><a href="shimmer-text/"><img src="../../.github/assets/gifs/shimmer-text.gif" width="100%" alt="A highlight sweeping across 'Thinking…' text"></a><br><b>Shimmer text</b> · pure CSS</td>
  </tr>
  <tr>
    <td align="center"><a href="sliding-tabs/"><img src="../../.github/assets/gifs/sliding-tabs.gif" width="100%" alt="A gradient pill sliding between tabs"></a><br><b>Sliding tabs</b> · CSS + 15 lines JS</td>
    <td align="center"><a href="success-check/"><img src="../../.github/assets/gifs/success-check.gif" width="100%" alt="A green circle and checkmark drawing themselves"></a><br><b>Success check</b> · SVG + CSS</td>
  </tr>
  <tr>
    <td align="center"><a href="like-burst/"><img src="../../.github/assets/gifs/like-burst.gif" width="100%" alt="A heart popping with a burst of sparks"></a><br><b>Like burst</b> · SVG + CSS + JS</td>
    <td align="center"><a href="split-text-reveal/"><img src="../../.github/assets/gifs/split-text-reveal.gif" width="100%" alt="A headline rising word by word from a mask"></a><br><b>Split text reveal</b> · CSS + JS splitter</td>
  </tr>
  <tr>
    <td align="center"><a href="magnetic-button/"><img src="../../.github/assets/gifs/magnetic-button.gif" width="100%" alt="A button pulled toward a moving cursor"></a><br><b>Magnetic button</b> · CSS vars + pointer JS</td>
    <td align="center"><a href="skeleton-reveal/"><img src="../../.github/assets/gifs/skeleton-reveal.gif" width="100%" alt="A skeleton card crossfading into real content"></a><br><b>Skeleton → content</b> · pure CSS</td>
  </tr>
  <tr>
    <td align="center"><a href="error-shake/"><img src="../../.github/assets/gifs/error-shake.gif" width="100%" alt="An invalid input shaking with a red ring"></a><br><b>Error shake</b> · CSS keyframes</td>
    <td align="center"><a href="spring-toggle/"><img src="../../.github/assets/gifs/spring-toggle.gif" width="100%" alt="Two switches snapping on and off with spring easing"></a><br><b>Spring toggle</b> · CSS + ARIA switch</td>
  </tr>
  <tr>
    <td align="center" width="50%"><a href="tooltip-open-close/"><img src="../../.github/assets/gifs/tooltip-open-close.gif" width="100%" alt="A tooltip fading in above a button"></a><br><b>Tooltip open/close</b> · CSS + JS positioning</td>
    <td align="center" width="50%"><a href="accordion/"><img src="../../.github/assets/gifs/accordion.gif" width="100%" alt="Accordion rows expanding one at a time"></a><br><b>Accordion</b> · CSS grid-rows + ARIA</td>
  </tr>
  <tr>
    <td align="center" colspan="2"><a href="text-scramble/"><img src="../../.github/assets/gifs/text-scramble.gif" width="50%" alt="Letters flickering through random glyphs before resolving into a word"></a><br><b>Text scramble</b> · 40 lines JS, reduced-motion aware</td>
  </tr>
</table>

## How to use one

Every `index.html` has the reusable code between `── snippet ──` comments. Everything under `// demo loop` only exists to animate the preview, so leave it out of your project.

```html
<!-- 1. copy the <style> block marked “snippet” -->
<!-- 2. copy the markup -->
<!-- 3. copy the <script> block marked “snippet” (if there is one) -->
```

The demos share [`_shared/demo.css`](_shared/demo.css) for the dark stage and color tokens (`--accent`, `--panel`, …). Each snippet falls back to its own values, so the stage file is optional.

## Credits & inspiration

| Snippet | Inspired by (catalog entry) |
|:--|:--|
| Number pop-in | <https://transitions.dev/transitions/number-pop-in/> |
| Shimmer text | <https://transitions.dev/transitions/shimmer-text/> |
| Sliding tabs | <https://transitions.dev/transitions/tabs-sliding/> |
| Success check | <https://transitions.dev/transitions/success-check/> |
| Like burst | <https://transitions.dev/transitions/like-button/> |
| Split text reveal | <https://motion.dev/examples/js-split-text> |
| Magnetic button | <https://motion.dev/examples/react-cursor-magnetic> |
| Skeleton → content | <https://transitions.dev/transitions/skeleton-loader-and-reveal/> |
| Error shake | <https://transitions.dev/transitions/error-state-shake/> |
| Spring toggle | <https://transitions.dev/transitions/toggle/> |
| Tooltip open/close | <https://transitions.dev/transitions/tooltip-open-close/> |
| Accordion | <https://transitions.dev/transitions/accordion/> |
| Text scramble | <https://motion.dev/examples/js-scramble-text> |

These are clean-room versions: no code was copied from the sites above. The same mapping is in [`SOURCES.json`](SOURCES.json) and the root [SOURCES.md](../../SOURCES.md).
