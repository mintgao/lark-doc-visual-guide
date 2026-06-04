# Source Reading

## Goal

Understand the source's structure before summarizing content. A visual guide should preserve the reader's path through the original, not flatten the document into generic bullets.

## Source Modes

| Source | First action | Notes |
| --- | --- | --- |
| Lark/Wiki URL or token | Fetch outline and block IDs | Use Lark tools only when available and authorized. |
| Feishu/Lark Minutes URL or token | Fetch minute metadata and transcript | Treat the transcript as the source of truth; use timestamps only as evidence anchors unless sequencing matters. |
| Exported Markdown or plain text | Build an outline from headings | Ask for missing source only if the provided text is too short to infer the argument. |
| Meeting notes or transcript | Identify agenda, decisions, objections, and actions | Do not treat timestamps as the main structure unless sequencing matters. |
| Whiteboard-heavy document | Inventory embedded whiteboards before designing | Existing visuals may be evidence, not decorations. |
| Spreadsheet/Base-backed document | Inspect linked data only when it supports the conclusion | Keep numbers that change the decision. |

## Lark Read Pattern

When Lark document tools are available, prefer this order:

1. Fetch outline, max depth 3, with IDs.
2. Read top-level sections selectively.
3. Drill into embedded sheets, bitables, media, or whiteboards only when they carry the argument.
4. Dedupe repeated container reads. If several anchors return the same callout or container section, read it once.

Common commands when using `lark-cli` directly:

```bash
lark-cli docs +fetch --api-version v2 --doc <doc-or-url> --scope outline --max-depth 3 --detail with-ids --as user
lark-cli docs +fetch --api-version v2 --doc <doc-or-url> --scope section --section <block-id> --detail with-ids --as user
```

Use XML when block IDs matter. If switching to Markdown for readability, use simple detail or accept that exact block IDs may not be present.

If a macOS Keychain or auth sandbox error blocks a Lark read, retry only through the environment's approved escalation path. Do not fabricate document content.

For Feishu/Lark Minutes, follow [lark-minutes.md](lark-minutes.md). Use the exported transcript as the primary source when the user asks to summarize, extract, or make a visual guide from meeting content. Built-in AI summaries, todos, and chapters can help orient the read, but should not replace transcript-based analysis.

## Access Gap Impact

When a referenced sheet, whiteboard, image, Libra report, linked wiki, or source
document is not read, classify the impact before drawing:

| Impact | Meaning | Visible note |
| --- | --- | --- |
| No impact | The source itself says enough; the link is background or duplicate evidence. | `未下钻外链，不影响主结论。` |
| Detail only | The link may add examples or exact rows, but should not change the thesis. | `未下钻，只影响细节。` |
| Could change judgment | The unread source may alter a metric, launch call, risk, or recommendation. | `未下钻，可能改变判断。` |

Use the stronger label when unsure. Do not put a strong rollout or priority
claim next to an unread critical report without saying whether the gap could
change the judgment.

## Text-Only Fallback

When no Lark access exists:

1. Build a heading outline from the provided text.
2. Estimate section roles: context, diagnosis, evidence, plan, risks, next steps.
3. Mark missing evidence explicitly.
4. Produce a local artifact and state that it is based only on the provided/exported text.

## Reading Notes Template

Use a compact note while reading:

```text
Source:
Main thesis candidate:
Top-level sections:
Evidence that changes the conclusion:
Turning point:
Recommended reading path:
Embedded resources to inspect:
Access gaps and impact:
```
