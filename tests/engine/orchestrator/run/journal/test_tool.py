from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalTransitionRefused
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState


class TestJournalRecorderTool:
    TICKET: ClassVar[str] = "T9.99"
    OWN_FILES: ClassVar[List[str]] = ["src/a.py"]
    PLAN: ClassVar[List[Dict[str, JsonValue]]] = [
        {"id": "K01", "title": "One", "brief": "Build K01."},
        {"id": "K02", "title": "Two", "brief": "Build K02."},
    ]

    def _clock(self) -> datetime:
        return datetime(2026, 12, 3, 9, 12, 0, tzinfo=UTC)

    def _begun(self, root: Path) -> JournalRecorder:
        git_dir = root / ".git"
        git_dir.mkdir()
        recorder = JournalRecorder(git_dir, self.TICKET, clock=self._clock)
        recorder.begin(self.OWN_FILES, self.PLAN)
        return recorder

    def _task(self, recorder: JournalRecorder, task_id: str) -> Dict[str, JsonValue]:
        data = json.loads(recorder.location().read_text(encoding="utf-8"))
        return next(task for task in data["tasks"] if task["id"] == task_id)

    def _text_without_tools(self, recorder: JournalRecorder) -> str:
        digests = {entry.id: entry.digest for entry in recorder.planner.task_digests(self.PLAN)}
        first, second = (recorder.planner.definition(task) for task in self.PLAN)
        data: Dict[str, JsonValue] = {
            "ticket": self.TICKET,
            "plan-digest": recorder.planner.plan_digest(self.PLAN),
            "own-files": list(self.OWN_FILES),
            "tasks": [
                {
                    "id": "K01",
                    "digest": digests["K01"],
                    "definition": first,
                    "state": "running",
                    "started": "2026-12-03T09:12:00Z",
                },
                {"id": "K02", "digest": digests["K02"], "definition": second, "state": "pending"},
            ],
        }
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def test_a_start_records_the_tool_of_the_task_only(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)

        journal = recorder.task_started("K01", "second-tool")

        task = journal.task("K01")
        assert task is not None
        assert task.tool == "second-tool"
        assert self._task(recorder, "K01")["tool"] == "second-tool"
        assert "tool" not in self._task(recorder, "K02")

    @pytest.mark.parametrize(
        ("state", "handoff"),
        [
            (JournalTaskState.HANDED_OFF, "pending/K01.patch"),
            (JournalTaskState.BLOCKED, None),
            (JournalTaskState.FAILED, None),
        ],
    )
    def test_the_end_of_a_task_keeps_the_tool_of_its_start(
        self, tmp_path: Path, state: JournalTaskState, handoff: Optional[str]
    ) -> None:
        recorder = self._begun(tmp_path)
        recorder.task_started("K01", "second-tool")

        recorder.task_ended("K01", state, handoff=handoff)

        assert self._task(recorder, "K01")["tool"] == "second-tool"

    def test_the_integration_of_a_task_keeps_its_tool(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.task_started("K01", "second-tool")
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")

        recorder.task_integrated("K01")

        task = self._task(recorder, "K01")
        assert task["state"] == "integrated"
        assert task["tool"] == "second-tool"

    def test_a_start_without_a_tool_writes_the_same_bytes_as_before(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)

        recorder.task_started("K01")

        assert "tool" not in self._task(recorder, "K01")
        assert recorder.location().read_bytes() == self._text_without_tools(recorder).encode("utf-8")

    def test_a_start_with_a_tool_of_none_writes_the_same_bytes_as_before(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)

        recorder.task_started("K01", None)

        assert recorder.location().read_bytes() == self._text_without_tools(recorder).encode("utf-8")

    @pytest.mark.parametrize("tool", ["third-tool", None])
    def test_a_restart_records_the_tool_it_is_given(self, tmp_path: Path, tool: Optional[str]) -> None:
        recorder = self._begun(tmp_path)
        recorder.task_started("K01", "second-tool")
        recorder.task_ended("K01", JournalTaskState.FAILED)

        recorder.task_started("K01", tool)

        assert self._task(recorder, "K01").get("tool") == tool

    @pytest.mark.parametrize("tool", ["", "Bad_Tool"])
    def test_a_bad_tool_is_refused_and_nothing_is_written(self, tmp_path: Path, tool: str) -> None:
        recorder = self._begun(tmp_path)
        before = recorder.location().read_bytes()

        with pytest.raises(SEJournalTransitionRefused):
            recorder.task_started("K01", tool)

        assert recorder.location().read_bytes() == before
