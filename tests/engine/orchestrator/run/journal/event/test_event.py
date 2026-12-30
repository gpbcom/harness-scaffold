from __future__ import annotations

# Standard library imports
import json
import logging
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalMissing,
    SEJournalTransitionRefused,
    SEJournalUnreadable,
)
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind


class TestJournalRecorderEvents:
    TICKET: ClassVar[str] = "T9.99"
    OWN_FILES: ClassVar[List[str]] = ["src/a.py"]
    NOW: ClassVar[datetime] = datetime(2026, 12, 3, 11, 0, 0, tzinfo=timezone(timedelta(hours=2)))
    NOW_UTC: ClassVar[datetime] = datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC)

    def _plan(self, k02_brief: str = "Build K02.") -> List[Dict[str, JsonValue]]:
        return [
            {"id": "K01", "title": "One", "brief": "Build K01."},
            {"id": "K02", "title": "Two", "brief": k02_brief},
        ]

    def _recorder(self, root: Path) -> JournalRecorder:
        git_dir = root / ".git"
        git_dir.mkdir(exist_ok=True)
        return JournalRecorder(git_dir, self.TICKET, clock=lambda: self.NOW)

    def _begun(self, root: Path) -> JournalRecorder:
        recorder = self._recorder(root)
        recorder.begin(self.OWN_FILES, self._plan())
        return recorder

    def test_a_stop_is_saved_with_its_reason_its_author_and_the_utc_time(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        journal = recorder.record_event(JournalEventKind.STOP, by="person", reason="Stopped by hand.")
        data = json.loads(recorder.location().read_text(encoding="utf-8"))
        assert data["events"] == [
            {"time": "2026-12-03T09:00:00Z", "kind": "stop", "by": "person", "reason": "Stopped by hand."}
        ]
        assert journal.events == self._recorder(tmp_path).events()
        assert journal.events[0].time == self.NOW_UTC
        assert journal.events[0].time.utcoffset() == timedelta(0)

    def test_an_event_is_recorded_by_the_engine_unless_told_otherwise(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.record_event(JournalEventKind.START)
        event = self._recorder(tmp_path).events()[0]
        assert (event.by, event.reason, event.pid) == ("engine", None, None)

    def test_a_launch_keeps_its_pid(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.record_event(JournalEventKind.LAUNCH, pid=4242)
        event = self._recorder(tmp_path).events()[0]
        assert event.kind == JournalEventKind.LAUNCH
        assert event.pid == 4242

    def test_several_events_keep_their_order(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        kinds = [JournalEventKind.LAUNCH, JournalEventKind.START, JournalEventKind.STOP, JournalEventKind.END]
        for kind in kinds:
            recorder.record_event(kind)
        assert [event.kind for event in self._recorder(tmp_path).events()] == kinds

    def test_there_are_no_events_without_a_journal(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        assert recorder.events() == []
        assert not recorder.exists()

    def test_recording_an_event_without_a_journal_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        with pytest.raises(SEJournalMissing):
            recorder.record_event(JournalEventKind.STOP)
        assert not recorder.exists()

    def test_an_unreadable_journal_gives_no_events(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.location().write_bytes(recorder.location().read_bytes()[:40])
        with pytest.raises(SEJournalUnreadable):
            recorder.events()

    def test_an_event_is_not_recorded_in_an_unreadable_journal(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.location().write_bytes(recorder.location().read_bytes()[:40])
        with pytest.raises(SEJournalUnreadable):
            recorder.record_event(JournalEventKind.STOP)

    @pytest.mark.parametrize(
        ("by", "reason", "pid"),
        [("", None, None), ("engine", "", None), ("engine", None, 0)],
    )
    def test_a_refused_event_leaves_the_journal_as_it_was(
        self, tmp_path: Path, by: str, reason: Optional[str], pid: Optional[int]
    ) -> None:
        recorder = self._begun(tmp_path)
        before = recorder.location().read_bytes()
        with pytest.raises(SEJournalTransitionRefused):
            recorder.record_event(JournalEventKind.STOP, by=by, reason=reason, pid=pid)
        assert recorder.location().read_bytes() == before

    def test_the_log_names_the_kind_and_the_ticket_but_never_the_reason(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        recorder = self._begun(tmp_path)
        caplog.clear()
        with caplog.at_level(logging.DEBUG):
            recorder.record_event(JournalEventKind.STOP, reason="Private words.")
        messages = [record.getMessage() for record in caplog.records]
        assert any("stop" in message and self.TICKET in message for message in messages)
        assert "Private words." not in caplog.text

    def test_every_task_transition_keeps_the_events(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.record_event(JournalEventKind.START)
        events = recorder.events()
        assert recorder.task_started("K01").events == events
        assert recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch").events == events
        assert recorder.task_integrated("K01").events == events
        assert self._recorder(tmp_path).events() == events

    def test_an_adopted_plan_keeps_the_events(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        recorder.record_event(JournalEventKind.STOP, reason="The plan changes.")
        events = recorder.events()
        adopted = recorder.adopt_plan(self.OWN_FILES, self._plan(k02_brief="Build K02 differently."))
        assert adopted.events == events
        assert self._recorder(tmp_path).events() == events

    def test_a_journal_without_events_is_written_byte_for_byte_as_before(self, tmp_path: Path) -> None:
        recorder = self._begun(tmp_path)
        plan = self._plan()
        expected = {
            "ticket": self.TICKET,
            "plan-digest": recorder.planner.plan_digest(plan),
            "own-files": self.OWN_FILES,
            "tasks": [
                {
                    "id": entry.id,
                    "digest": entry.digest,
                    "state": "pending",
                    "definition": recorder.planner.definition(task),
                }
                for entry, task in zip(recorder.planner.task_digests(plan), plan, strict=True)
            ],
        }
        rendered = json.dumps(expected, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        assert recorder.location().read_bytes() == rendered.encode("utf-8")
