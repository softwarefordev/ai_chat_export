import json
import tempfile
import unittest
from pathlib import Path

from ai_chat_export.ide import load_ide_conversation
from ai_chat_export.transcript import AGENT_FOLLOWUP_QUERY, build_transcript


class IdeTranscriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_followup_query_is_excluded_from_prompts(self):
        folder = self.root / "agent-transcripts" / "room"
        folder.mkdir(parents=True)
        lines = [
            _user(AGENT_FOLLOWUP_QUERY),
            _user("River map"),
            _assistant([{"type": "text", "text": "Mapped."}]),
        ]
        (folder / "room.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        conversation, prompts = load_ide_conversation(folder)
        self.assertEqual(prompts, ["River map"])
        transcript = build_transcript(conversation.messages, prompts)
        you = [block for block in transcript.blocks if block.kind == "you"]
        self.assertEqual([block.text for block in you], ["River map"])
        self.assertNotIn(AGENT_FOLLOWUP_QUERY, "\n".join(block.text for block in you))

    def test_embedded_followup_jsonl_merges_agent_stretch(self):
        """Local regression: IDE JSONL with Cursor task-result continuations."""
        folder = self.root / "agent-transcripts" / "followup-chat"
        folder.mkdir(parents=True)
        first = "v1 should only read EXIF data."
        second = "will this solution support the .arw variant of .raw files?"
        lines = [
            _user(first, timestamp="Monday, Oct 19, 2026, 10:04 AM (UTC-4)"),
            _assistant([{"type": "text", "text": "EXIF-only locks the CLI."}]),
            _user(
                AGENT_FOLLOWUP_QUERY,
                timestamp="Monday, Oct 19, 2026, 10:25 AM (UTC-4)",
            ),
            _assistant([{"type": "text", "text": "Planning finished."}]),
            _user(
                AGENT_FOLLOWUP_QUERY,
                timestamp="Monday, Oct 19, 2026, 10:26 AM (UTC-4)",
            ),
            _assistant([{"type": "text", "text": "Validate succeeded."}]),
            _user(second, timestamp="Monday, Oct 19, 2026, 10:57 AM (UTC-4)"),
            _assistant([{"type": "text", "text": "Yes. .arw is treated as RAW."}]),
        ]
        (folder / "followup-chat.jsonl").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        conversation, prompts = load_ide_conversation(folder)
        self.assertEqual(prompts, [first, second])
        transcript = build_transcript(conversation.messages, prompts)
        you = [block for block in transcript.blocks if block.kind == "you"]
        agents = [block for block in transcript.blocks if block.kind == "agent"]
        self.assertEqual([block.text for block in you], [first, second])
        self.assertEqual(len(agents), 2)
        self.assertIn("EXIF-only locks the CLI.", agents[0].text)
        self.assertIn("Planning finished.", agents[0].text)
        self.assertIn("Validate succeeded.", agents[0].text)
        self.assertEqual(agents[1].text, "Yes. .arw is treated as RAW.")
        visible = "\n".join(block.text for block in transcript.blocks)
        self.assertEqual(visible.count(first), 1)
        self.assertNotIn(AGENT_FOLLOWUP_QUERY, visible)

    def test_lines_become_one_agent_stretch_with_a_caption(self):
        folder = self.root / "agent-transcripts" / "room"
        folder.mkdir(parents=True)
        lines = [
            _user("River map"),
            _assistant([{"type": "text", "text": "First reply"}]),
            json.dumps({"type": "turn_ended", "status": "success"}),
            _assistant(
                [
                    {"type": "text", "text": "Second reply"},
                    {
                        "type": "tool_use",
                        "name": "Shell",
                        "input": {
                            "command": "secret-command-text",
                            "description": "List the map files",
                        },
                    },
                ]
            ),
            json.dumps({"type": "note", "text": "NOT-IN-BODY"}),
        ]
        (folder / "room.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        conversation, prompts = load_ide_conversation(folder)
        transcript = build_transcript(
            conversation.messages,
            prompts,
            show_tools=True,
            skipped=conversation.skipped,
        )
        agents = [block for block in transcript.blocks if block.kind == "agent"]
        self.assertEqual(len(agents), 1)
        self.assertIn("First reply", agents[0].text)
        self.assertIn("Second reply", agents[0].text)
        self.assertEqual(agents[0].captions, ["Ran List the map files"])
        self.assertNotIn("secret-command-text", agents[0].captions[0])
        body = "\n".join(block.text for block in transcript.blocks)
        self.assertNotIn("NOT-IN-BODY", body)
        self.assertNotIn("turn_ended", body)
        self.assertIn("Skipped unrecognized data line 5", transcript.footer)


def _user(query: str, *, timestamp: str | None = None) -> str:
    parts: list[str] = []
    if timestamp:
        parts.append(f"<timestamp>{timestamp}</timestamp>")
    parts.append(f"<user_query>\n{query}\n</user_query>")
    return json.dumps(
        {
            "role": "user",
            "message": {"content": [{"type": "text", "text": "\n\n".join(parts)}]},
        }
    )


def _assistant(content: list[dict]) -> str:
    return json.dumps({"role": "assistant", "message": {"content": content}})


if __name__ == "__main__":
    unittest.main()
