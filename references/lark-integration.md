# Lark Integration

## Principle

This skill can work without Lark tools. Use Lark-specific operations only when the environment exposes the relevant skill or CLI and the user has access.

## Tool Routing

| Need | Prefer |
| --- | --- |
| Read a Docx/Wiki document | `lark-doc` or `lark-cli docs +fetch --api-version v2` |
| Read a Feishu/Lark Minutes source | `lark-minutes` plus `lark-cli vc +notes --minute-tokens` |
| Inspect a linked sheet | `lark-sheets` |
| Inspect a linked Base/Bitable | `lark-base` |
| Query or update a whiteboard | `lark-whiteboard` |
| Upload or manage files in Drive | `lark-drive` |

When multiple Lark skills are available, let `lark-doc` identify embedded tokens first, then switch to the focused skill for that embedded resource.

## Safe Mutation Defaults

Default behavior:
- Do not update the original document.
- Do not create a new whiteboard.
- Do not overwrite an existing whiteboard.
- Do not upload the guide unless the user asks.

Mutation is allowed when the user explicitly asks for phrases like:
- "insert this into the doc"
- "update the whiteboard"
- "create a visual guide in this Lark document"
- "replace the existing guide"

When mutating:
1. State the target document or whiteboard token.
2. Prefer idempotent update options when available.
3. Use overwrite only for intentional full replacement.
4. Report what changed.

## Reading Embedded Resources

Drill into an embedded resource only if it supports the source argument:
- Sheet/Base: metrics, segment table, ownership table, options matrix.
- Whiteboard: existing architecture, process, timeline, or AI-generated cover that readers already depend on.
- Images: diagrams or screenshots that contain unique evidence.

Skip embedded resources that are decorative or unrelated, but mention skipped critical resources if access fails.

## Lark Command Notes

Common direct CLI patterns:

```bash
lark-cli docs +fetch --api-version v2 --doc <doc-or-url> --scope outline --max-depth 3 --detail with-ids --as user
lark-cli docs +fetch --api-version v2 --doc <doc-or-url> --scope section --section <block-id> --detail with-ids --as user
```

For whiteboard creation, update, rendering, and overwrite behavior, follow the installed `lark-whiteboard` skill if available. Do not copy a large whiteboard workflow into this skill; keep this skill focused on document-to-guide reasoning.
