# Maintenance

## Release Checklist

Before sharing or installing a new version:

1. Run skill validation:

```bash
python3 /Users/bytedance/.codex/skills/.system/skill-creator/scripts/quick_validate.py <skill-dir>
```

2. Run fixture checks:

```bash
python3 <skill-dir>/tests/test_check_environment.py
python3 <skill-dir>/scripts/check_environment.py --json
python3 <skill-dir>/scripts/check_svg.py <skill-dir>/tests/fixtures/good_guide.svg
python3 <skill-dir>/scripts/check_svg.py <skill-dir>/tests/fixtures/bad_guide.svg
```

The environment test should pass. The environment script should print valid JSON. The good SVG fixture should pass. The bad SVG fixture should fail because unsupported SVG features and missing text are detected.

3. Scan for unresolved scaffolding:

```bash
rg -n "TO""DO|TB""D|fill[ ]in|place""holder" <skill-dir>
```

4. Review `agents/openai.yaml`:
- `display_name` matches the skill.
- `short_description` is user-facing and concise.
- `default_prompt` contains literal `$lark-doc-visual-guide`.

5. Confirm no private document content is included in fixtures or references.

## Forward-Test Prompts

Use fresh agents when the environment and user permit subagent validation. Pass the skill path and a task, not the intended answer.

Text-only scenario:

```text
Use $lark-doc-visual-guide at <skill-dir> to turn this exported planning-note excerpt into a one-page visual guide. Produce local SVG and explain what you could not verify visually.
```

Lark-connected scenario:

```text
Use $lark-doc-visual-guide at <skill-dir> to create a visual reading guide for this Lark document URL. Do not modify the original document unless explicitly asked.
```

Whiteboard-heavy scenario:

```text
Use $lark-doc-visual-guide at <skill-dir> to inspect this document with embedded whiteboards and propose the best single-page guide. Explain which embedded resources matter.
```

Portrait long-form scenario:

```text
Use $lark-doc-visual-guide at <skill-dir> to turn this long source into one portrait long image that helps me understand the whole argument. Humanize all visible copy, preserve research boundaries, and deliver editable SVG plus a 2x PNG.
```

## Change Guidelines

- Keep `SKILL.md` concise; move details to references.
- Add scripts only for deterministic checks or repeated fragile tasks.
- Keep fixtures public and tiny.
- Add new references only when the detail would otherwise bloat `SKILL.md`.
- Re-run validation after every behavior change.
