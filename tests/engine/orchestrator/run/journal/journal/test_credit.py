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
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalMissing,
    SEJournalTaskIntegrated,
    SEJournalTransitionRefused,
    SEJournalUnknownTask,
)
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping


class TestJournalRecorderCredit:
    TICKET: ClassVar[str] = "T9.99"
    OWN_FILES: ClassVar[List[str]] = ["src/a.py"]
    DIGEST: ClassVar[str] = "sha256:" + "b" * 64

    def _plan(self) -> List[Dict[str, JsonValue]]:
        return [
            {"id": "K01", "title": "One", "brief": "Build K01."},
            {"id": "K02", "title": "Two", "brief": "Build K02."},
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

    def _wait(self, reason: CreditWaitReason = CreditWaitReason.REQUESTS_SPENT) -> CreditWait:
        until = datetime(2026, 12, 3, 10, 0, 0, tzinfo=UTC) if reason is CreditWaitReason.RATE_LIMITED else None
        return CreditWait(task="K01", provider="anthropic", reason=reason, until=until)

    def _shaping(self) -> StepShaping:
        return StepShaping.model_validate(
            {
                "inputs": [{"kind": "agent-pack", "name": "standard", "version": "1.2.0", "hash": self.DIGEST}],
                "tool-calls": {"read": 2},
            }
        )

    def _read(self, recorder: JournalRecorder, task_id: str = "K01") -> JournalTask:
        journal = JournalRecorder(recorder.git_dir, self.TICKET).journal()
        assert journal is not None
        task = journal.task(task_id)
        assert task is not None
        return task

    def _on_disk(self, recorder: JournalRecorder, task_id: str) -> Dict[str, JsonValue]:
        data = json.loads(recorder.location().read_text(encoding="utf-8"))
        return next(task for task in data["tasks"] if task["id"] == task_id)

    def _end(self, recorder: JournalRecorder, state: JournalTaskState) -> None:
        recorder.task_started("K01", tool="claude-code")
        handoff = "pending/K01.patch" if state == JournalTaskState.HANDED_OFF else None
        recorder.task_ended("K01", state, handoff=handoff, shaping=self._shaping())

    @pytest.mark.parametrize("reason", list(CreditWaitReason))
    def test_a_pending_task_records_its_wait(self, tmp_path: Path, reason: CreditWaitReason) -> None:
        recorder = self._recorder(tmp_path)
        before = self._read(recorder)

        saved = recorder.task_waiting("K01", self._wait(reason))

        task = self._read(recorder)
        assert task.credit_wait == self._wait(reason)
        assert task.model_dump(exclude={"credit_wait"}) == before.model_dump(exclude={"credit_wait"})
        assert saved == recorder.journal()
        assert self._read(recorder, "K02").credit_wait is None

    @pytest.mark.parametrize("state", [JournalTaskState.HANDED_OFF, JournalTaskState.BLOCKED, JournalTaskState.FAILED])
    def test_an_ended_task_may_wait_and_keeps_its_other_fields(self, tmp_path: Path, state: JournalTaskState) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, state)
        before = self._read(recorder)

        recorder.task_waiting("K01", self._wait())

        task = self._read(recorder)
        assert task.credit_wait == self._wait()
        assert task.model_dump(exclude={"credit_wait"}) == before.model_dump(exclude={"credit_wait"})

    def test_no_wait_clears_the_one_recorded(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, JournalTaskState.BLOCKED)
        before = self._read(recorder)
        recorder.task_waiting("K01", self._wait())

        saved = recorder.task_waiting("K01", None)

        assert self._read(recorder) == before
        assert saved == recorder.journal()
        assert "credit-wait" not in self._on_disk(recorder, "K01")

    def test_the_file_holds_the_wait_under_its_kebab_case_key(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)

        recorder.task_waiting("K01", self._wait())

        assert self._on_disk(recorder, "K01")["credit-wait"] == self._wait().model_dump(
            mode="json", by_alias=True, exclude_none=True
        )
        assert "credit-wait" not in self._on_disk(recorder, "K02")

    def test_starting_a_waiting_task_clears_its_wait(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        recorder.task_waiting("K01", self._wait())

        recorder.task_started("K01")

        assert self._read(recorder).credit_wait is None
        assert "credit-wait" not in self._on_disk(recorder, "K01")

    @pytest.mark.parametrize("state", [JournalTaskState.HANDED_OFF, JournalTaskState.BLOCKED, JournalTaskState.FAILED])
    def test_a_task_that_waited_ends_with_no_wait(self, tmp_path: Path, state: JournalTaskState) -> None:
        recorder = self._recorder(tmp_path)
        recorder.task_waiting("K01", self._wait())

        self._end(recorder, state)

        assert self._read(recorder).credit_wait is None

    @pytest.mark.parametrize("waits", [True, False])
    def test_a_running_task_is_refused(self, tmp_path: Path, waits: bool) -> None:
        recorder = self._recorder(tmp_path)
        recorder.task_started("K01")
        before = recorder.location().read_bytes()
        wait: Optional[CreditWait] = self._wait() if waits else None

        with pytest.raises(SEJournalTransitionRefused):
            recorder.task_waiting("K01", wait)

        assert recorder.location().read_bytes() == before

    @pytest.mark.parametrize("waits", [True, False])
    def test_an_integrated_task_is_refused(self, tmp_path: Path, waits: bool) -> None:
        recorder = self._recorder(tmp_path)
        self._end(recorder, JournalTaskState.HANDED_OFF)
        recorder.task_integrated("K01")
        before = recorder.location().read_bytes()
        wait: Optional[CreditWait] = self._wait() if waits else None

        with pytest.raises(SEJournalTaskIntegrated):
            recorder.task_waiting("K01", wait)

        assert recorder.location().read_bytes() == before

    def test_an_unknown_task_id_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)

        with pytest.raises(SEJournalUnknownTask):
            recorder.task_waiting("K99", self._wait())

    def test_a_wait_without_a_journal_is_refused(self, tmp_path: Path) -> None:
        recorder = JournalRecorder(self._git_dir(tmp_path), self.TICKET)

        with pytest.raises(SEJournalMissing):
            recorder.task_waiting("K01", self._wait())

        assert not recorder.exists()
