# Proposal

## Why

Cursor IDE agent transcripts inject a synthetic continuation as a `user_query` — typically “Briefly inform the user about the task result…” — after tool work. The exporter treats that text as a real User turn, so documentation exports (for example `insert_chat.html` from chat `68595120-631a-4b67-9cad-b244d759e3cf`) show the same prompt repeated between agent stretches.

## What Changes

- Default HTML and Markdown transcripts omit Cursor agent follow-up prompts that are not typed by the user, including the known task-result continuation `user_query`.
- Those messages do not open a new User section and do not break an Agent stretch: consecutive assistant text on either side stays under one Agent heading.
- Catalog titles that would otherwise use that continuation as the first query line skip it and use the next real query (or the id when none remains).
- No new CLI flag. `--verbose` and `--detail` still do not surface these as User turns.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `session-export`: Default transcript and Agent stretch omit synthetic Cursor follow-up `user_query` text; IDE catalog title skips that text when choosing the first query line.

## Impact

- `ai_chat_export/transcript.py`: recognize and drop follow-up prompts when building User blocks / deciding stretch boundaries.
- `ai_chat_export/ide.py`: skip the same text when deriving the catalog title from the first query.
- Tests under `tests/test_transcript.py`, `tests/test_ide.py`, and ideally a regression against the known synthetic string.
- README only if it documents what counts as a user query; no new dependencies; stores stay read-only.
