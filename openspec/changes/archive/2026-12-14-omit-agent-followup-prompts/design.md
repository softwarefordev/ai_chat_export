# Design

## Context

See proposal.md for why. IDE JSONL transcripts store Cursor’s post-tool continuation as a normal user message whose `user_query` is the fixed task-result text. `build_transcript` treats every non-empty `user_query` as a User block and flushes the Agent stretch. `_first_query_line` uses the same extraction for catalog titles. Observed sample: chat `68595120-631a-4b67-9cad-b244d759e3cf` / `insert_chat.html` repeats that continuation many times between real prompts.

## Goals / Non-Goals

**Goals:**

- One shared predicate decides “this query is a Cursor agent follow-up,” used by transcript building and IDE title selection.
- Omitting a follow-up does not flush the open Agent stretch.
- Exact known continuation text is filtered; real user text that happens to mention “task result” elsewhere stays visible when it is not that prompt.

**Non-Goals:**

- A new flag to show follow-ups.
- Filtering other synthetic Cursor wrappers (`timestamp`-only lines are already omitted; `conversation_summary` / `cursor_commands` stay on `--detail`).
- Heuristics that drop arbitrary repeated consecutive User queries.
- Changing Copilot sources unless they reuse the same transcript path (they share `build_transcript` only after their own loaders).

## Decisions

### Match the known continuation string, not a broad heuristic

Treat a query as a follow-up when its stripped text equals the Cursor task-result continuation (case-sensitive exact match after whitespace normalize with `str.strip()`). That string is stable across hundreds of local transcripts. Optionally also treat a query as a follow-up when it is that string truncated with an ellipsis and still starts with the same prefix — only if tests see that variant in fixtures; otherwise exact match alone is enough.

Alternative considered: drop any consecutive duplicate User query. Rejected — a user can legitimately repeat a short reply (“yes”), and duplicates are not the root cause here.

Alternative considered: omit any `user_query` that lacks a preceding human action. Rejected — too vague and would hide real prompts after silent tool-only stretches.

### Filter after `query_text`, before emitting a User block

In `build_transcript`, after computing `query`, if the query is a follow-up and there are no images/detail that should still show, skip the User block and do not call `flush()`. Assistant messages then continue the same stretch. Prefer a small helper (for example `is_agent_followup_query`) in `transcript.py` so IDE title logic can import it.

### Title selection skips the same queries

`_first_query_line` already walks user messages until `query_text` is non-empty. Add the follow-up check there so a transcript that somehow starts with only continuations does not title the row with that boilerplate.

### Keep follow-ups out of the typed-prompt list when practical

`load_ide_conversation` collects every `user_query` into `prompts` for `split_user_text`. Excluding follow-ups from that list avoids treating them as typed anchors if a message is ever split oddly. Not required for the HTML symptom (those lines are sole `user_query` parts), but cheap and consistent.

## Risks / Trade-offs

- [Cursor changes the continuation wording] → Exact-match filter stops matching; exports show the new text until the constant is updated. Prefer a named constant and a focused test so the update is one place.
- [A user literally types that exact sentence as a prompt] → It would be omitted. Extremely unlikely; acceptable trade-off for documentation exports.
- [Verbose/detail users expect to see every JSONL user line] → Spec keeps follow-ups out of User sections in all modes; they remain in the source transcript on disk.

## Migration Plan

No data migration. Re-export affected chats to refresh HTML/Markdown. Rollback is removing the follow-up predicate.

## Open Questions

None.
