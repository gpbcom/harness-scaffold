from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping


class TestJournalRecorderShaping:
    TICKET: ClassVar[str] = "T9.99"
    OWN_FILES: ClassVar[List[str]] = ["src/a.py"]
    DIGEST: ClassVar[str] = "sha256:" + "b" * 64

    def _plan(self, k02_brief: str = "Build K02.") -> List[Dict[str, JsonValue]]:
        return [
            {"id": "K01", "title": "One", "brief": "Build K01."},
            {"id": "K02", "title": "Two", "brief": k02_brief},
        ]

    def _stepping_clock(self) -> Callable[[], datetime]:
        ticks = {"count": 0}

        def clock() -> datetime:
            ticks["count"] += 1
            return datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC) + timedelta(minutes=ticks["count"])

        return clock

    def _git_dir(self, root: Path) -> Path:
        git_dir = root / ".git"
        git_dir.mkdir()
        return git_dir

    def _recorder(self, root: Path) -> JournalRecorder:
        recorder = JournalRecorder(self._git_dir(root), self.TICKET, clock=self._stepping_clock())
        recorder.begin(self.OWN_FILES, self._plan())
        return recorder

    def _shaping(self) -> StepShaping:
        return StepShaping.model_validate(
            {
                "inputs": [
                    {"kind": "agent-pack", "name": "standard", "version": "1.2.0", "hash": self.DIGEST},
                    {"kind": "override", "path": "overrides/coder.md", "hash": self.DIGEST},
                ],
                "company-source": "https://example.com/company.git",
                "company-version": "3.0.0",
                "tool-calls": {"read": 2},
                "refusals": [{"hook": "guard-push", "tool": "shell"}],
            }
        )

    def _recorded(self, recorder: JournalRecorder, task_id: str) -> Optional[StepShaping]:
        journal = JournalRecorder(recorder.git_dir, self.TICKET).journal()
        assert journal is not None
        task = journal.task(task_id)
        assert task is not None
        return task.shaping

    def _end(self, recorder: JournalRecorder, task_id: str, state: JournalTaskState) -> None:
        recorder.task_started(task_id)
        handoff = f"pending/{task_id}.patch" if state == JournalTaskState.HANDED_OFF else None
        recorder.task_ended(task_id, state, handoff=handoff, shaping=self._shaping())

    @pytest.mark.parametrize("state", [JournalTaskState.HANDED_OFF, JournalTaskState.BLOCKED, JournalTaskState.FAILED])
    def test_an_ended_task_keeps_what_shaped_its_step(self, tmp_path: Path, state: JournalTaskState) -> None:
        recorder = self._recorder(tmp_path)

        self._end(recorder, "K01", state)

        assert self._recorded(recorder, "K01") == self._shaping()
        assert self._recorded(recorder, "K02") is None
        assert recorder.leftovers() == []

    def test_a_task_ended_without_a_record_has_none(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        recorder.task_started("K01")

        recorder.task_ended("K01", JournalTaskState.FAILED)

        assert self._recorded(recorder, "K01") is None

    def test_an_integrated_task_keeps_its_record(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, "K01", JournalTaskState.HANDED_OFF)

        recorder.task_integrated("K01")

        assert self._recorded(recorder, "K01") == self._shaping()

    def test_an_adopted_plan_keeps_the_record_of_each_task_it_keeps(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, "K01", JournalTaskState.HANDED_OFF)
        recorder.task_integrated("K01")
        self._end(recorder, "K02", JournalTaskState.BLOCKED)
        first, second = self._plan()

        recorder.adopt_plan(self.OWN_FILES, [{**first, "title": "One, reworded"}, second])

        assert self._recorded(recorder, "K01") == self._shaping()
        assert self._recorded(recorder, "K02") == self._shaping()

    def test_an_adopted_plan_gives_a_changed_task_no_record(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, "K02", JournalTaskState.BLOCKED)

        recorder.adopt_plan(self.OWN_FILES, self._plan(k02_brief="Build K02 differently."))

        assert self._recorded(recorder, "K02") is None

    def test_starting_a_task_again_clears_its_record(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, "K01", JournalTaskState.BLOCKED)

        recorder.task_started("K01")

        assert self._recorded(recorder, "K01") is None

    def test_a_journal_written_without_records_is_read_and_written_as_it_was(self, tmp_path: Path) -> None:
        recorder = JournalRecorder(self._git_dir(tmp_path), self.TICKET)
        data: Dict[str, JsonValue] = {
            "ticket": self.TICKET,
            "plan-digest": self.DIGEST,
            "own-files": [*self.OWN_FILES],
            "tasks": [
                {
                    "id": "K01",
                    "digest": self.DIGEST,
                    "state": "integrated",
                    "started": "2026-12-03T09:01:00Z",
                    "ended": "2026-12-03T09:02:00Z",
                    "handoff": "pending/K01.patch",
                    "tool": "claude-code",
                    "definition": self.DIGEST,
                },
                {"id": "K02", "digest": self.DIGEST, "state": "pending"},
            ],
        }
        before = json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        path = recorder.location()
        path.parent.mkdir(parents=True)
        path.write_bytes(before.encode("utf-8"))

        journal = recorder.parse(path)

        assert [task.shaping for task in journal.tasks] == [None, None]
        assert recorder.to_json(journal).encode("utf-8") == path.read_bytes()
