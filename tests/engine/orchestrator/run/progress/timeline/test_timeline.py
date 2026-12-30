from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import ClassVar, List, Optional

import pytest

from hscaffold.engine.orchestrator.run.progress.session.session import SessionProbe
from hscaffold.engine.orchestrator.run.progress.timeline.timeline import RunTimeline
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.status import RunStatus
from tests.engine.orchestrator.run.progress.timeline.probe_stand_in import SessionProbeStandIn


class TestRunTimeline:
    NOW: ClassVar[datetime] = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)
    STALL_AFTER_S: ClassVar[int] = 1200
    LIVE_PID: ClassVar[int] = 4242
    DEAD_PID: ClassVar[int] = 1717

    def _ago(self, minutes: int) -> datetime:
        return self.NOW - timedelta(minutes=minutes)

    def _event(
        self, kind: JournalEventKind, minutes: int, pid: Optional[int] = None, reason: Optional[str] = None
    ) -> JournalEvent:
        return JournalEvent(time=self._ago(minutes), kind=kind, pid=pid, reason=reason)

    def _launch(self, minutes: int = 60, pid: int = LIVE_PID) -> JournalEvent:
        return self._event(JournalEventKind.LAUNCH, minutes, pid=pid)

    def _journal(self, events: List[JournalEvent], states: Optional[List[JournalTaskState]] = None) -> RunJournal:
        tasks = []
        for number, state in enumerate(states or [JournalTaskState.RUNNING], start=1):
            tasks.append(
                {
                    "id": f"K0{number}",
                    "digest": "sha256:" + "a" * 64,
                    "state": state,
                    "started": self._ago(50),
                    "handoff": f"handoff/K0{number}.patch",
                }
            )
        return RunJournal.model_validate(
            {
                "ticket": "T9.54",
                "plan-digest": "sha256:" + "0" * 64,
                "own-files": ["src/a.py"],
                "tasks": tasks,
                "events": events,
            }
        )

    def _state(self, journal: RunJournal, changed_minutes: Optional[int] = 1, merged: bool = False) -> RunStatus:
        timeline = RunTimeline(probe=SessionProbeStandIn([self.LIVE_PID]))
        changed_at = None if changed_minutes is None else self._ago(changed_minutes)
        return timeline.state(journal, changed_at, self.NOW, self.STALL_AFTER_S, merged=merged)

    def test_the_default_probe_is_a_session_probe(self) -> None:
        assert isinstance(RunTimeline().probe, SessionProbe)

    def test_a_launch_and_a_start_resume_a_run(self) -> None:
        assert RunTimeline.RESUME_KINDS == [JournalEventKind.LAUNCH, JournalEventKind.START]
        assert RunTimeline.SESSION_GONE_TEXT == "the session process is gone"

    def test_a_long_tool_call_of_a_live_session_is_live(self) -> None:
        status = self._state(self._journal([self._launch()]), changed_minutes=30)

        assert status.state == RunWatchState.LIVE
        assert status.ticket_id == "T9.54"
        assert status.silent_s == pytest.approx(1800)

    def test_a_silent_live_session_with_no_running_task_is_stalled(self) -> None:
        journal = self._journal([self._launch()], [JournalTaskState.PENDING])

        status = self._state(journal, changed_minutes=30)

        assert status.state == RunWatchState.STALLED
        assert status.silent_s == pytest.approx(1800)

    @pytest.mark.parametrize("changed_minutes", [None, 0, 1, 20])
    def test_a_healthy_live_run_is_live_with_no_reason(self, changed_minutes: Optional[int]) -> None:
        journal = self._journal([self._launch()], [JournalTaskState.PENDING])

        status = self._state(journal, changed_minutes=changed_minutes)

        assert status.state == RunWatchState.LIVE
        assert status.reason is None
        assert status.stopped_s == 0.0
        if changed_minutes is None:
            assert status.silent_s is None
        else:
            assert status.silent_s == pytest.approx(changed_minutes * 60)

    @pytest.mark.parametrize("kind", [JournalEventKind.LAUNCH, JournalEventKind.START])
    def test_a_resumed_run_is_live_and_counts_only_the_time_until_the_resume(self, kind: JournalEventKind) -> None:
        journal = self._journal(
            [
                self._launch(60, self.DEAD_PID),
                self._event(JournalEventKind.STOP, 40, reason="lunch"),
                self._event(kind, 25, pid=self.LIVE_PID),
            ]
        )

        status = self._state(journal)

        assert status.state == RunWatchState.LIVE
        assert status.reason is None
        assert status.stopped_s == pytest.approx(900)

    def test_a_stopped_run_gives_the_reason_and_counts_the_time_up_to_now(self) -> None:
        journal = self._journal([self._launch(), self._event(JournalEventKind.STOP, 10, reason="lunch")])

        status = self._state(journal)

        assert status.state == RunWatchState.STOPPED
        assert status.reason == "lunch"
        assert status.stopped_s == pytest.approx(600)

    def test_the_time_stopped_adds_up_every_stop(self) -> None:
        journal = self._journal(
            [
                self._launch(60),
                self._event(JournalEventKind.STOP, 50),
                self._launch(45),
                self._event(JournalEventKind.STOP, 10),
            ]
        )

        assert RunTimeline().stopped_s(journal, self.NOW) == pytest.approx(900)

    def test_a_run_never_stopped_has_no_time_stopped(self) -> None:
        assert RunTimeline().stopped_s(self._journal([self._launch()]), self.NOW) == 0.0

    @pytest.mark.parametrize("finished", [False, True])
    def test_a_dead_session_ends_a_finished_run_and_stops_an_unfinished_one(self, finished: bool) -> None:
        states = [JournalTaskState.INTEGRATED if finished else JournalTaskState.RUNNING]
        journal = self._journal([self._launch(pid=self.DEAD_PID)], states)

        status = self._state(journal, changed_minutes=30)

        assert status.state == (RunWatchState.ENDED if finished else RunWatchState.STOPPED)
        assert status.reason == (None if finished else RunTimeline.SESSION_GONE_TEXT)

    def test_a_run_with_no_launch_or_start_is_stopped(self) -> None:
        status = self._state(self._journal([]))

        assert status.state == RunWatchState.STOPPED
        assert status.reason == RunTimeline.SESSION_GONE_TEXT

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            ([JournalTaskState.INTEGRATED], RunWatchState.ENDED),
            ([JournalTaskState.INTEGRATED, JournalTaskState.FAILED], RunWatchState.FAILED),
        ],
    )
    def test_an_end_after_the_launch_ends_or_fails_the_run(
        self, states: List[JournalTaskState], expected: RunWatchState
    ) -> None:
        journal = self._journal([self._launch(), self._event(JournalEventKind.END, 5)], states)

        assert self._state(journal).state == expected

    def test_an_end_with_no_launch_ends_the_run(self) -> None:
        journal = self._journal([self._event(JournalEventKind.END, 5)])

        assert self._state(journal).state == RunWatchState.ENDED

    def test_an_end_before_the_last_launch_is_forgotten(self) -> None:
        journal = self._journal([self._launch(60), self._event(JournalEventKind.END, 40), self._launch(10)])

        assert self._state(journal).state == RunWatchState.LIVE

    @pytest.mark.parametrize(
        ("kind", "pid"),
        [
            (JournalEventKind.LAUNCH, LIVE_PID),
            (JournalEventKind.LAUNCH, DEAD_PID),
            (JournalEventKind.STOP, None),
            (JournalEventKind.END, None),
        ],
    )
    def test_a_merged_run_is_merged_whatever_the_journal_says(self, kind: JournalEventKind, pid: Optional[int]) -> None:
        journal = self._journal([self._launch(), self._event(kind, 30, pid=pid)])

        status = self._state(journal, changed_minutes=30, merged=True)

        assert status.state == RunWatchState.MERGED
