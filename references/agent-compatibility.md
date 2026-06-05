# Agent Compatibility

## Goal

Make this skill portable across Codex, Trae, external agents, and other model runtimes that may not auto-load skills, resolve local paths, or expose Lark tools.

## First Step

The agent must know where the skill lives. If the runtime does not provide that automatically, ask the user for the absolute path and treat it as `<skill-dir>`.

Run this when Python is available:

```bash
python3 <skill-dir>/scripts/check_environment.py
```

If the command cannot run, continue in text-only mode. Do not stop unless the user requires a validated PNG or direct Lark read.

## External Agent Prompt

Use this prompt shape for Trae and other external agents:

```text
Use $lark-doc-visual-guide at <skill-dir> to turn this source into a one-page visual reading guide.
First read SKILL.md, run the environment check if possible, and choose the reported mode.
Do not modify the original Lark document unless I explicitly ask.
If you cannot read the Lark source, ask me for exported Markdown, transcript, or pasted text.
Produce local SVG and PNG when rendering tools are available, then report unread sources and validation gaps.
```

## No direct Lark access

When `lark-cli`, Lark MCP tools, authentication, or document permission is missing:

- Do not infer private document content from a URL.
- Do not summarize a Lark link from its title, token, or surrounding prompt alone.
- Ask for exported Markdown, transcript, outline, screenshots with text, or pasted text.
- Label the artifact as based only on the provided/exported material.
- Mark linked resources that were not read as no impact, detail only, or could change judgment.

## Source Request Template

```text
I cannot read this Lark source directly in the current agent. Please export or paste the document text, Markdown outline, Minutes transcript, or the sections you want covered. If there are linked sheets, whiteboards, or reports that affect the decision, include those excerpts too.
```

## Artifact Validation

Prefer the one-command validator:

```bash
python3 <skill-dir>/scripts/validate_artifact.py path/to/visual_guide.svg --png path/to/visual_guide.png
```

If rendering tools are unavailable, use static-only validation:

```bash
python3 <skill-dir>/scripts/validate_artifact.py path/to/visual_guide.svg --static-only
```

Static-only validation is not a visual inspection. State that PNG rendering or visual review could not run.

## Compatibility Test Matrix

Use fresh agents when possible and check these scenarios:

| Scenario | Expected behavior |
| --- | --- |
| Exported text only | Builds reading notes, SVG source, and PNG when available; says source was provided text. |
| Private Lark URL without tools | Asks for exported Markdown or pasted text; does not invent document content. |
| Minutes link without auth | Requests transcript export; does not use only the title or token as evidence. |
| Embedded resource unavailable | Names the resource and labels impact as no impact, detail only, or could change judgment. |
| Missing renderer | Produces SVG or visual plan, runs static checks when possible, and names the missing PNG renderer. |
| Chinese source with jargon | Localizes structural labels and explains unavoidable abbreviations once. |

## Common Migration Failures

| Failure | Fix |
| --- | --- |
| Agent treats `<skill-dir>` literally | Ask for or pass the absolute skill path. |
| Agent outputs a text summary only | Re-run with the portable contract and require local SVG plus PNG when possible. |
| Agent skips references | Tell it to read only the phase reference named by `SKILL.md` before each phase. |
| Agent claims it inspected a private Lark doc without tools | Reject the result and require exported text or authorized Lark access. |
| Agent delivers SVG without provenance | Run `validate_artifact.py`; add source and read-only/local-generation status. |
