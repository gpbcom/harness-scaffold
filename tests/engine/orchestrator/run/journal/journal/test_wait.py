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
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalMissing, SEJournalTransitionRefused
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind


class TestWait:
    TICKET: ClassVar[str] = "T9.99"
    OWN_FILES: ClassVar[List[str]] = ["src/a.py"]
    NOW: ClassVar[datetime] = datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC)

    def _plan(self, brief: str = "Build K01.") -> List[Dict[str, JsonValue]]:
        return [{"id": "K01", "title": "One", "brief": brief}]

    def _recorder(self, root: Path) -> JournalRecorder:
        git_dir = root / ".git"
        git_dir.mkdir(exist_ok=True)
        return JournalRecorder(git_dir, self.TICKET, clock=lambda: self.NOW)

    def _begun(self, root: Path) -> JournalRecorder:
        recorder = self._recorder(root)
        recorder.begin(self.OWN_FILES, self._plan())
        return recorder

    def _record_waits(self, recorder: JournalRecorder) -> None:
        recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason="max-running", task="K01", waited_s=12.5)
        recorder.record_event(JournalEventKind.SLOT_GIVE_UP, by="check-hook", task="K01", waited_s=600)

    def test_each_wait_is_read_back_with_its_task_and_the_time_waited(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)

        self._record_waits(recorder)

        events = self._recorder(tmp_path).events()
        assert [(event.kind.value, event.task, event.waited_s, event.time) for event in events] == [
            ("throttle-wait", "K01", 12.5, self.NOW),
            ("slot-give-up", "K01", 600.0, self.NOW),
        ]

    def test_the_file_holds_the_task_and_the_waited_time_under_their_kebab_case_keys(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)

        self._record_waits(recorder)

        data = json.loads(recorder.location().read_text(encoding="utf-8"))
        assert data["events"] == [
            {
                "time": "2026-12-03T09:00:00Z",
                "kind": "throttle-wait",
                "by": "engine",
                "reason": "max-running",
                "task": "K01",
                "waited-s": 12.5,
            },
            {
                "time": "2026-12-03T09:00:00Z",
                "kind": "slot-give-up",
                "by": "check-hook",
                "task": "K01",
                "waited-s": 600.0,
            },
        ]

    def test_an_event_without_a_task_or_a_waited_time_is_written_as_before(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)

        recorder.record_event(JournalEventKind.START, task=None, waited_s=None)

        data = json.loads(recorder.location().read_text(encoding="utf-8"))
        assert data["events"] == [{"time": "2026-12-03T09:00:00Z", "kind": "start", "by": "engine"}]

    def test_an_adopted_plan_keeps_the_waits(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        self._record_waits(recorder)
        events = recorder.events()

        adopted = recorder.adopt_plan(self.OWN_FILES, self._plan(brief="Build K01 differently."))

        assert adopted.events == events
        assert self._recorder(tmp_path).events() == events

    @pytest.mark.parametrize(("task", "waited_s"), [("", 1.0), ("K01", -1.0)])
    def test_a_refused_wait_leaves_the_journal_as_it_was(
        self, tmp_path: Path, task: Optional[str], waited_s: Optional[float]
    ) -> None:
        recorder = self._begun(tmp_path)
        before = recorder.location().read_bytes()

        with pytest.raises(SEJournalTransitionRefused):
            recorder.record_event(JournalEventKind.START, task=task, waited_s=waited_s)

        assert recorder.location().read_bytes() == before

    def test_a_wait_without_a_journal_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)

        with pytest.raises(SEJournalMissing):
            recorder.record_event(JournalEventKind.START, task="K01", waited_s=1.0)

        assert not recorder.exists()
