---
name: lark-doc-visual-guide
description: Use when turning Feishu/Lark Wiki, Docx, docs, Minutes/妙记 links, meeting notes, long analysis notes, or whiteboard-heavy documents into a single visual reading guide, executive infographic, portrait long-form overview, document map, or reading path. Trigger the portrait long-form mode when the user asks for a long image, an overview of the whole source, or help understanding the source's argument.
metadata:
  version: 1.5.0
---

# Lark Doc Visual Guide

## Overview

Create one visual guide that helps a reader understand a long source before reading it. Use either a compact one-page form or a portrait long-form guide. The guide must expose the source's thesis, argument sequence, evidence, turning point, recommended reading path, and decision implication.

Default to local artifacts and no source mutation. Insert an image, create a whiteboard, or update a Lark document only when the user explicitly asks.

## Portable Agent Contract

For Codex, Trae, and other external agents, follow this contract before using any phase-specific reference:

- First resolve the skill directory. If the platform does not expose an automatic skill path, use the absolute repository path supplied by the user as `<skill-dir>`.
- Run `python3 <skill-dir>/scripts/check_environment.py` when Python is available. If it cannot run, continue in `text-only` mode and say validation could not run.
- Do not fabricate Lark content. If a private Lark URL, Minutes URL, linked sheet, whiteboard, or embedded resource cannot be read, say so and ask for exported Markdown, transcript, or pasted text.
- Keep the original source read-only by default. Only insert, upload, create, overwrite, or update Lark content when the user explicitly asks.
- Deliver SVG and PNG for local visual artifacts whenever rendering tools are available: keep the SVG editable and render the PNG at 2x by default. If PNG rendering is unavailable, deliver the SVG or visual plan and name the missing renderer.
- In the final response, provide artifact paths, state whether the original document was modified, and mention unread sections or embedded resources that could affect the judgment.

## Preflight

Run the dependency check before choosing a workflow:

```bash
python3 <skill-dir>/scripts/check_environment.py
```

If the script is unavailable or Python cannot run, continue in text-only mode and state that local dependency checks could not run.

Use the reported mode:
- `full`: read Lark sources, inspect embedded resources, and run local validation.
- `connected`: read Lark sources, then use whatever local render/static checks are available.
- `enhanced`: ask for exported text/Markdown, then use local rendering helpers.
- `basic`: ask for source text/Markdown and run SVG static checks.
- `text-only`: produce the visual plan and clearly state that local validation could not run.

For dependency meaning and installation guidance, read [dependencies.md](references/dependencies.md) when the report shows missing tools or the user asks how to install them.

For Trae, non-Codex agents, or other model runtimes, read [agent-compatibility.md](references/agent-compatibility.md) before continuing.

## Workflow

1. **Choose source mode**
   - Feishu/Lark Minutes URL/token (`/minutes/<minute_token>`): read [source-reading.md](references/source-reading.md), then [lark-minutes.md](references/lark-minutes.md), and use the exported transcript as the primary meeting source.
   - Lark URL/token with Lark tools available: read [source-reading.md](references/source-reading.md), then [lark-integration.md](references/lark-integration.md).
   - User-provided Markdown, text, transcript, or exported outline: read [source-reading.md](references/source-reading.md).
   - Existing whiteboard-heavy document: read [source-reading.md](references/source-reading.md) and [lark-integration.md](references/lark-integration.md).

2. **Read structure before content**
   - Prefer outline, headings, section IDs, and embedded resource inventory before full text.
   - Pull only the sections needed to understand the argument, unless the source is short.
   - Track source section names or block IDs so the visual can preserve a reading path.

3. **Extract the argument**
   - Read [argument-extraction.md](references/argument-extraction.md).
   - Produce a one-sentence thesis, diagnosis, evidence set, turning point, recommendation, and "so what."
   - Write a 3-5 step argument spine that explains how the source reaches its conclusion.
   - Capture the research method, sample, exclusions, time period, and other boundaries that affect how strongly the guide may state the conclusion.
   - Label inferred conclusions when the source implies them but does not state them.

4. **Choose delivery mode**
   - Use portrait long-form mode when the user explicitly asks for a long image, or asks both to overview the whole source and help them understand it.
   - Otherwise choose the compact visual form that best fits the information.
   - Read [visual-forms.md](references/visual-forms.md) for mode selection and long-form structure.

5. **Rewrite for plain reading**
   - Read [plain-language.md](references/plain-language.md).
   - Translate meeting jargon and abstract packaging into direct business language before drawing.
   - When a Humanizer skill is available, use it on every visible title, label, card sentence, table cell, conclusion, caveat, and source note. Otherwise run the built-in humanized copy audit.
   - Preserve claim strength, metrics, denominators, scope, source caveats, and inference labels during rewriting.
   - Do not label visible output as "plain language", "simple version", or "in other words"; the writing itself should be plain.

6. **Build the visual structure**
   - Select a form from the information structure, not from keywords alone.
   - Prefer one strong structure over a dense mind map that mirrors the outline.
   - For portrait long-form guides, use one vertical story: thesis, argument spine, evidence or branches, turning point, decision translation, research boundaries, source, and reading path.
   - When the source contains product or business recommendations, translate them into a concrete mapping such as user decision, result unit, page focus, and missing capability.

7. **Render and verify**
   - Read [rendering-qa.md](references/rendering-qa.md).
   - Create editable source first, normally SVG for local artifacts.
   - Render a 2x PNG preview with `scripts/render_svg_png.py`; PNG output is required for local artifacts.
   - If producing SVG, run `scripts/check_svg.py` before claiming the artifact is ready.
   - Run `scripts/check_png.py` directly only when debugging or checking a PNG produced elsewhere.
   - Inspect the rendered result for clipped text, overlap, weak hierarchy, missing source claims, awkward CJK wrapping, card or table density, and portrait scrolling order.

8. **Deliver**
   - Show the PNG inline when the client supports local image previews.
   - Provide download paths for both PNG and SVG, or the Lark result.
   - State whether the original document was modified.
   - Mention any sections or embedded resources that were not accessible.

## Quality Bar

A good guide lets a reader answer these in under one minute:
- What is the document trying to prove?
- How does the argument reach that conclusion?
- What evidence changes the conclusion?
- Where does the reasoning turn?
- What should I read next if I need detail?
- What decision or action does the document imply?
- What research or source boundary limits the conclusion?

Avoid:
- Rewriting every heading into a prettier outline.
- Dense mind maps with no thesis.
- Portrait card walls with no argument spine or visible turning point.
- Decorative diagrams that do not encode the argument.
- Cropped SVG/PNG previews or invisible text.
- Unlabeled inference.
- Consultant-style jargon, slogan titles, or visible "plain language" labels.
- Updating Lark content without explicit user intent.

## References

Load only the reference needed for the current phase:

| Need | Read |
| --- | --- |
| Feishu/Lark Minutes URL/token, 妙记, or recording transcript source | [lark-minutes.md](references/lark-minutes.md) |
| Lark outline/section strategy or text-only fallback | [source-reading.md](references/source-reading.md) |
| Turning a long source into an argument model | [argument-extraction.md](references/argument-extraction.md) |
| Removing jargon and writing direct reader-facing copy | [plain-language.md](references/plain-language.md) |
| Choosing and designing the visual form | [visual-forms.md](references/visual-forms.md) |
| Rendering, SVG constraints, and QA checks | [rendering-qa.md](references/rendering-qa.md) |
| Missing dependency, degraded mode, or installation guidance | [dependencies.md](references/dependencies.md) |
| Trae, external agents, non-Codex installation, or portable prompts | [agent-compatibility.md](references/agent-compatibility.md) |
| Optional Lark document, sheet, base, or whiteboard operations | [lark-integration.md](references/lark-integration.md) |
| Maintaining or releasing this skill | [maintenance.md](references/maintenance.md) |
