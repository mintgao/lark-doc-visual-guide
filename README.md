# Lark Doc Visual Guide

Portable agent skill for turning Feishu/Lark documents, Wiki pages, Minutes, meeting notes, and long analysis notes into a compact visual reading guide or portrait long-form overview.

The skill produces local visual artifacts by default and only mutates Lark content when explicitly requested.

## Install

For Codex, clone this repository directly into your skills directory:

```bash
mkdir -p ~/.codex/skills
git clone <repo-url> ~/.codex/skills/lark-doc-visual-guide
```

Or clone it anywhere and copy the skill folder:

```bash
mkdir -p ~/.codex/skills/lark-doc-visual-guide
cp -R /path/to/lark-doc-visual-guide/. ~/.codex/skills/lark-doc-visual-guide/
```

Restart Codex after installing or updating the skill.

### External agents

For Trae or other external agents, clone the repository anywhere and pass the absolute skill path in the prompt:

```bash
git clone <repo-url> /path/to/lark-doc-visual-guide
python3 /path/to/lark-doc-visual-guide/scripts/check_environment.py
```

Then ask the agent to use `$lark-doc-visual-guide` at that path. If the agent cannot read local files automatically, paste `SKILL.md` plus the referenced phase file it asks for.

## Use

Ask Codex with the skill name:

```text
Use $lark-doc-visual-guide to turn this Feishu/Lark document into a one-page visual reading guide.
```

For a portrait long-form overview:

```text
Use $lark-doc-visual-guide to turn this Feishu/Lark document into one long image that helps me understand the whole argument. Humanize all visible copy.
```

For external agents, include the path explicitly:

```text
Use $lark-doc-visual-guide at /path/to/lark-doc-visual-guide to turn this source into a one-page visual reading guide. Do not modify the original Lark document unless I explicitly ask. If direct Lark access is unavailable, ask for exported Markdown, transcript, or pasted text. Produce SVG and PNG when possible.
```

The skill can work in degraded modes when Lark access or local renderers are unavailable. Run the environment check to see the current mode:

```bash
python3 scripts/check_environment.py
```

For non-Codex usage, read `references/agent-compatibility.md`.

## Validate

Run the local checks before opening a branch or publishing a release:

```bash
python3 tests/test_check_environment.py
python3 tests/test_rendering_pipeline.py
python3 tests/test_agent_compatibility.py
python3 scripts/check_environment.py --json
python3 scripts/validate_artifact.py tests/fixtures/good_guide.svg --static-only
python3 scripts/check_svg.py tests/fixtures/good_guide.svg
python3 scripts/check_svg.py tests/fixtures/bad_guide.svg
```

The bad fixture is expected to fail; it verifies that unsupported SVG features and missing text are detected.

## Iterate

Use normal Git branches for changes:

```bash
git checkout -b codex/your-change
```

Keep `SKILL.md` concise, put phase-specific details in `references/`, and add scripts only for deterministic checks or repeated fragile work.

## License

License is not set yet. Choose the intended public or internal license before publishing this repository broadly.
