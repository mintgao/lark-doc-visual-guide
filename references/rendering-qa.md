# Rendering QA

## Default Artifact Flow

1. Create editable source, normally `visual_guide.svg`.
2. Run static SVG checks when the artifact is SVG.
3. Render the required PNG preview with `scripts/render_svg_png.py`.
4. Inspect the preview for layout, text, and source coverage.
5. Deliver both source and PNG preview paths. Show the PNG inline when the
   client supports local image previews.

Use the bundled renderer script instead of ad hoc Chrome commands:

```bash
python3 scripts/render_svg_png.py path/to/visual_guide.svg --out path/to/visual_guide.png --scale 2
```

The script chooses renderers in this order:

1. `resvg`
2. `rsvg-convert`
3. `inkscape`
4. Chrome / Edge headless fallback

Dedicated SVG renderers are preferred because they are faster, deterministic, and avoid browser background services. Chrome is only a bounded fallback; the script terminates its process group after the screenshot is written or after the timeout.

For a screen-sized preview, use `--scale 1`. For delivery quality, use the default `--scale 2` unless the user requests a smaller PNG.

For portrait long-form guides, prefer a 1200-1600px SVG source width and allow
height to follow the argument. Confirm that the 2x PNG dimensions exactly match
the intended source dimensions multiplied by two.

## Static SVG Check

From the skill directory:

```bash
python3 scripts/check_svg.py path/to/visual_guide.svg
```

The checker catches deterministic issues:
- Invalid XML.
- Missing positive dimensions or viewBox.
- Missing non-empty text.
- Too few visible drawing/text elements.
- Unsupported SVG features such as `filter`, `clipPath`, `mask`, `pattern`, and `radialGradient`.
- Warning when no provenance/source text is present.
- Warning when text baselines sit too close to a card bottom.
- Warning when provenance/source text sits too close to the canvas bottom.
- Warning when a Chinese guide uses English structural labels such as `So what`.
- Warning when a decision metric appears without nearby evidence context such as
  sample, scope, threshold, date window, or unread-source caveat.
- Warning when a Chinese guide contains a cluster of unexplained internal abbreviations.

The checker does not prove the graphic is beautiful, complete, or unclipped. It is a fast gate before visual inspection.

## PNG Check

`scripts/render_svg_png.py` runs `scripts/check_png.py` automatically. Use `check_png.py` directly only for PNGs produced outside the renderer script:

```bash
python3 scripts/check_png.py path/to/visual_guide.png --expected-width 3200 --expected-height 2140
```

The PNG checker verifies:
- Valid PNG structure.
- Expected dimensions.
- Non-empty non-background content.
- Warning when visible content sits close to image edges.

## SVG Constraints For Lark-Friendly Output

Prefer:
- `<rect>`, `<circle>`, `<ellipse>`, `<polygon>`, `<line>`, `<polyline>`, `<path>`, `<text>`, `<tspan>`, and `<g>`.
- Positive `width`, `height`, and `viewBox`.
- Real text nodes, not outlined text paths.
- Orthogonal connectors for process and architecture diagrams.
- Provenance text that names the source and says whether the original was modified
  or the artifact was generated locally/read-only.
- Visible disclosure when a referenced sheet, whiteboard, link, or embedded resource
  could not be read and therefore was not used as evidence.
- An impact label for unread critical resources: no impact, detail only, or
  could change judgment.
- At least 16-24px of visual breathing room below the last line inside cards.
- At least 32-40px between provenance/source text baselines and the canvas bottom.

Avoid:
- `<filter>`, `<radialGradient>`, `<pattern>`, `<clipPath>`, and `<mask>`.
- Tiny text that is only readable after zooming.
- Text placed exactly at card edges.
- Card body text whose final baseline is within roughly 18px of the card bottom.
- Source/provenance text pressed against the canvas edge.
- Source screenshots as the only evidence when the user needs an editable guide.

## Visual Inspection Checklist

Before claiming completion, inspect the rendered output when possible:

- Title and thesis are readable.
- Reading order is obvious.
- No important text is clipped, hidden, or overlapping.
- Evidence supports the thesis.
- The turning point is visually distinct.
- The "so what" or decision implication is visible.
- Prominent numbers have denominator, sample, scope, or caveat when needed.
- Source/provenance text is present, readable, and not pressed against the canvas edge.
- Any inaccessible referenced resources are named in a short visible note.
- Unread critical sources say whether they only affect details or could change the judgment.
- Internal abbreviations are explained once or collected in a compact glossary.
- The artifact dimensions match the intended output, not a cropped thumbnail.

For portrait long-form guides, also inspect:
- The top, middle, and bottom of the actual rendered image, not only a thumbnail.
- The vertical reading order remains obvious through every section transition.
- The argument spine appears before detailed evidence.
- The turning point is visually distinct from ordinary section headers.
- CJK line breaks read naturally and do not leave isolated punctuation.
- Cards and tables remain legible at normal mobile or document viewing width.
- Research method, sample, exclusions, time risk, and inference labels are
  visible when they limit the conclusion.
- Source, revision when available, read-only status, and recommended reading
  path appear near the end without touching the canvas edge.

Static checks cannot certify these long-form properties. Complete a full-image
visual inspection before delivery.

Do not rely on macOS Quick Look thumbnails for wide SVGs; they may crop or square the preview. Do not use `sips` as the primary SVG renderer; it is not reliable for SVG input. Verify actual rendered dimensions.

## If Rendering Tools Are Missing

PNG delivery is required. If `render_svg_png.py` reports that no renderer is available, stop and tell the user which dependency is missing:

```text
SVG checks passed, but I cannot produce the required PNG because no SVG renderer is available. Install `resvg` or `librsvg` (`rsvg-convert`) and rerun the renderer script.
```

Never claim visual inspection was completed unless the rendered image or browser view was actually inspected.
