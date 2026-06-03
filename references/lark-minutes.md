# Lark Minutes Sources

## Goal

Use a Feishu/Lark Minutes recording as a first-class source for a visual guide. The transcript is the primary evidence; built-in AI artifacts are orientation aids unless the user asks to show those artifacts directly.

## Trigger

Use this flow when the source is:
- A URL shaped like `https://<host>/minutes/<minute_token>`.
- A bare `minute_token`.
- A user request mentioning 妙记, Lark Minutes, meeting recording, recording transcript, or a recording-based meeting summary.

## Read Pattern

1. Extract the token from the final URL path segment and strip query strings or fragments.
2. Fetch basic metadata:

```bash
lark-cli minutes minutes get --params '{"minute_token":"<minute_token>"}' --format json
```

3. Fetch meeting artifacts and export the transcript:

```bash
lark-cli vc +notes --as user --minute-tokens <minute_token> --format json --output-dir minutes --overwrite
```

4. Read `artifacts.transcript_file` from the JSON output. If summary, todos, or chapters are missing, continue from the transcript.
5. Build reading notes from agenda, decisions, objections, action items, open questions, and recurring points. Do not make a timestamp timeline the main structure unless the discussion sequence is the argument.
6. Preserve evidence anchors with speaker names and timestamps when they support an important claim.

## Related Documents

The `--minute-tokens` path may not expose meeting-level `shared_doc_tokens`. If related meeting documents are required:
- Try to map the Minutes source back to a meeting with `vc +search` by title, time, owner, or participants, then inspect that meeting with `vc +notes --meeting-ids`.
- If no meeting mapping is available, say the related documents were not exposed by the Minutes artifact path.
- Ask for document titles or links, or use Drive/open-time search only when the user has explicitly asked you to recover those documents.

Do not invent related documents from meeting content or keywords.

## Auth And Permissions

Use user identity for `vc +notes`. Missing scopes commonly include:
- `minutes:minutes:readonly`
- `minutes:minutes.artifacts:read`
- `minutes:minutes.transcript:export`
- `vc:note:read`

When authorization fails, follow the installed `lark-shared` auth flow. If command output contains `_notice.update`, finish the user's current request and then mention the available `lark-cli update`.

## Output Notes

In the final artifact or response, include:
- Minutes title, URL or token, duration, and source date when available.
- Transcript path used for analysis.
- Any inaccessible artifacts, missing related documents, or inferred conclusions.
