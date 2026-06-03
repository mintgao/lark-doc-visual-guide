# Lark Doc Visual Guide

Codex skill for turning Feishu/Lark documents, Wiki pages, Minutes, meeting notes, and long analysis notes into a single visual reading guide.

The skill produces local visual artifacts by default and only mutates Lark content when explicitly requested.

## Install

Clone this repository directly into your Codex skills directory:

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

## Use

Ask Codex with the skill name:

```text
Use $lark-doc-visual-guide to turn this Feishu/Lark document into a one-page visual reading guide.
```

The skill can work in degraded modes when Lark access or local renderers are unavailable. Run the environment check to see the current mode:

```bash
python3 scripts/check_environment.py
```

## Validate

Run the local checks before opening a branch or publishing a release:

```bash
python3 tests/test_check_environment.py
python3 tests/test_rendering_pipeline.py
python3 scripts/check_environment.py --json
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
