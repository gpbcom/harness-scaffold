from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader

AGENT = "a1"


def at(clock: str) -> str:
    return f"2026-05-01T{clock}"


def epoch(clock: str) -> float:
    return datetime.fromisoformat(at(clock)).timestamp()


def a_row(clock: str, message_id: str, content: JsonTypes.Value) -> JsonTypes.Object:
    return {"timestamp": at(clock), "message": {"id": message_id, "model": "m", "usage": {}, "content": content}}


def a_call(timeout: JsonTypes.Value = 1800000, tool_id: str = "toolu_1", name: str = "Bash") -> JsonTypes.Value:
    tool_input: Dict[str, JsonTypes.Value] = {"command": "x"}
    if timeout is not None:
        tool_input["timeout"] = timeout
    return [{"type": "tool_use", "id": tool_id, "name": name, "input": tool_input}]


def an_answer(tool_id: str = "toolu_1") -> JsonTypes.Value:
    return [{"type": "tool_result", "tool_use_id": tool_id}]


def write_rows(run: Path, rows: List[JsonTypes.Object]) -> None:
    text = "\n".join(json.dumps(row) for row in rows) + "\n"
    run.joinpath(f"agent-{AGENT}.jsonl").write_text(text, encoding="utf-8")


class TestAgentActivity:
    def test_without_a_transcript_and_a_meta_file_nothing_is_known(self, tmp_path: Path) -> None:
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.agent_type == ""
        assert activity.first_row_at is None
        assert activity.last_row_at is None
        assert activity.turns == 0
        assert activity.pending_tool == ""
        assert activity.pending_since is None
        assert activity.pending_timeout_s is None

    def test_the_first_and_the_last_row_are_the_earliest_and_the_latest_stamps(self, tmp_path: Path) -> None:
        write_rows(tmp_path, [a_row("10:05:00", "m2", []), a_row("10:00:00", "m1", []), a_row("10:09:00", "m3", [])])
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.first_row_at == epoch("10:00:00")
        assert activity.last_row_at == epoch("10:09:00")

    @pytest.mark.parametrize(
        ("ids", "turns"),
        [(["m1", "m1"], 1), (["m1", "m2", "m3"], 3)],
        ids=["two rows of one message", "three messages"],
    )
    def test_turns_count_each_message_id_once(self, tmp_path: Path, ids: List[str], turns: int) -> None:
        write_rows(tmp_path, [a_row(f"10:0{index}:00", message_id, []) for index, message_id in enumerate(ids)])
        assert TranscriptReader().agent_activity(tmp_path, AGENT).turns == turns

    def test_a_tool_call_without_an_answer_is_pending(self, tmp_path: Path) -> None:
        write_rows(tmp_path, [a_row("10:00:00", "m1", []), a_row("10:01:00", "m2", a_call())])
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.pending_tool == "Bash"
        assert activity.pending_since == epoch("10:01:00")
        assert activity.pending_timeout_s == 1800.0

    def test_a_tool_call_answered_later_is_not_pending(self, tmp_path: Path) -> None:
        write_rows(tmp_path, [a_row("10:00:00", "m1", a_call()), a_row("10:01:00", "m2", an_answer())])
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.pending_tool == ""
        assert activity.pending_since is None
        assert activity.pending_timeout_s is None

    @pytest.mark.parametrize("timeout", [None, True, False], ids=["missing", "true", "false"])
    def test_a_missing_or_bool_timeout_is_unknown(self, tmp_path: Path, timeout: Optional[bool]) -> None:
        write_rows(tmp_path, [a_row("10:00:00", "m1", a_call(timeout))])
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.pending_tool == "Bash"
        assert activity.pending_timeout_s is None

    def test_the_last_unanswered_tool_call_wins(self, tmp_path: Path) -> None:
        write_rows(
            tmp_path,
            [
                a_row("10:00:00", "m1", a_call(60000, "toolu_1", "Read")),
                a_row("10:01:00", "m2", a_call(120000, "toolu_2", "Grep")),
            ],
        )
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.pending_tool == "Grep"
        assert activity.pending_since == epoch("10:01:00")
        assert activity.pending_timeout_s == 120.0

    def test_the_agent_type_is_read_from_the_meta_file(self, tmp_path: Path) -> None:
        meta = tmp_path / f"agent-{AGENT}.meta.json"
        meta.write_text(json.dumps({"agentType": "implementer"}), encoding="utf-8")
        assert TranscriptReader().agent_activity(tmp_path, AGENT).agent_type == "implementer"

    def test_malformed_rows_raise_nothing(self, tmp_path: Path) -> None:
        good = json.dumps(a_row("10:00:00", "m1", a_call()))
        bad_content = json.dumps({"timestamp": at("10:01:00"), "message": {"id": "m2", "content": "text"}})
        text = f"{good}\nnot json at all\n{bad_content}\n"
        tmp_path.joinpath(f"agent-{AGENT}.jsonl").write_text(text, encoding="utf-8")
        activity = TranscriptReader().agent_activity(tmp_path, AGENT)
        assert activity.pending_tool == "Bash"
