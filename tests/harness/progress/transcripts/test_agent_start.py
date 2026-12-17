from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader

AGENT = "a1"
RELAYED = "[Workflow harness \N{EM DASH} user request] The harness relays, verbatim and indented, the request."
TASK = "[Workflow harness \N{EM DASH} computed task] The task text below was computed at runtime."


def epoch(stamp: str) -> float:
    return datetime.fromisoformat(stamp).timestamp()


def a_queued_message(stamp: str) -> JsonTypes.Object:
    return {"type": "attachment", "timestamp": stamp, "attachment": {"type": "queued_command", "prompt": "Pause now."}}


def a_user_row(stamp: str, content: JsonTypes.Value) -> JsonTypes.Object:
    return {"type": "user", "timestamp": stamp, "message": {"role": "user", "content": content}}


def a_reply(stamp: str) -> JsonTypes.Object:
    message: JsonTypes.Object = {"id": "m1", "model": "m", "usage": {"input_tokens": 3, "output_tokens": 4}}
    return {"type": "assistant", "timestamp": stamp, "message": {**message, "content": []}}


def write_rows(run: Path, rows: List[JsonTypes.Object]) -> None:
    text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    run.joinpath(f"agent-{AGENT}.jsonl").write_text(text, encoding="utf-8")


class TestAgentStart:
    """An agent's time starts at its own task, never at a message copied from the conversation (TKT-10, L-96)."""

    @pytest.mark.parametrize(
        "relayed",
        [RELAYED, [{"type": "text", "text": RELAYED}]],
        ids=["a request as text", "a request as blocks"],
    )
    def test_the_messages_copied_from_the_conversation_do_not_start_the_agent(
        self, tmp_path: Path, relayed: JsonTypes.Value
    ) -> None:
        write_rows(
            tmp_path,
            [
                a_queued_message("2026-05-01T16:54:39"),
                a_queued_message("2026-05-02T09:04:40"),
                a_user_row("2026-05-02T09:04:40", relayed),
                a_user_row("2026-05-02T09:05:41", TASK),
                a_reply("2026-05-02T09:06:11"),
            ],
        )
        reader = TranscriptReader()
        window = reader.agent_window(tmp_path, AGENT)
        activity = reader.agent_activity(tmp_path, AGENT)
        assert reader.agent_stats(tmp_path, AGENT).duration == 30.0
        assert tuple(window)[:2] == (epoch("2026-05-02T09:05:41"), epoch("2026-05-02T09:06:11"))
        assert (activity.first_row_at, activity.last_row_at) == tuple(window)[:2]

    def test_an_agent_interrupted_before_its_first_reply_still_starts_at_its_task(self, tmp_path: Path) -> None:
        write_rows(
            tmp_path,
            [
                a_user_row("2026-05-02T09:00:00", TASK),
                a_user_row("2026-05-02T09:20:00", [{"type": "text", "text": "[Request interrupted by user]"}]),
            ],
        )
        assert TranscriptReader().agent_stats(tmp_path, AGENT).duration == 1200.0

    def test_an_agent_without_its_task_yet_has_no_time(self, tmp_path: Path) -> None:
        write_rows(tmp_path, [a_queued_message("2026-05-01T16:54:39"), a_user_row("2026-05-02T09:04:40", RELAYED)])
        reader = TranscriptReader()
        assert reader.agent_stats(tmp_path, AGENT).duration is None
        assert tuple(reader.agent_window(tmp_path, AGENT))[:2] == (None, None)
