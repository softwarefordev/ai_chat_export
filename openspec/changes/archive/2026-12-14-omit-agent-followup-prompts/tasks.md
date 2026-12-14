# Tasks

## 1. Transcript filter

- [x] 1.1 Add a named constant and `is_agent_followup_query` helper in `ai_chat_export/transcript.py` for the Cursor task-result continuation text, and verify a focused unit assertion matches the stripped exact string and rejects ordinary prompts
- [x] 1.2 In `build_transcript`, skip emitting a User block (and do not flush the Agent stretch) when the computed query is a follow-up with no images or detail; verify `tests/test_transcript.py` covers omit + stretch merge scenarios from the delta spec

## 2. IDE catalog and prompts

- [x] 2.1 Use the same helper in `ide.py` `_first_query_line` (and exclude follow-ups from the prompts list in `load_ide_conversation`) so catalog titles skip the continuation; verify `tests/test_ide.py` (or catalog coverage) uses a fixture where the first `user_query` is the continuation and a later real query becomes the title

## 3. Regression check

- [x] 3.1 Add a local IDE JSONL tempfile regression (embedded follow-up turns, no external chat/folder) and verify the visible transcript keeps real prompts, omits continuations, and merges the Agent stretch; run the relevant unittest module(s) and confirm they pass

## Workflow follow-up

- Archive the change after review and implementation are complete.
