from __future__ import annotations

import logging
from datetime import timedelta
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.progress.entry.entry import ProgressEntryReader
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.engine.orchestrator.run.progress.source.source import ProgressSource
from hscaffold.engine.orchestrator.run.progress.state.state import AgentStateJudge
from hscaffold.engine.orchestrator.run.progress.timeline.timeline import RunTimeline
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from tests.engine.orchestrator.run.progress.conftest import ConsoleKit
from tests.engine.orchestrator.run.progress.source.journal.helpers import (
    NOW,
    PATCH_NAME,
    START,
    TICKET,
    TITLE,
    a_begun_recorder,
    a_healthy_run,
    a_patch,
    a_recorder,
    a_source,
    changed_at,
    end,
    record,
    start,
    the_tasks,
    the_waves,
)


class TestJournalProgressSource:
    def test_the_source_is_a_progress_source_with_defaults(self, tmp_path: Path) -> None:
        source = JournalProgressSource(a_begun_recorder(tmp_path, [START]), TITLE, the_tasks(), the_waves())
        assert isinstance(source, ProgressSource)
        assert source.config == OrchestratorConfig()
        assert isinstance(source.timeline, RunTimeline)
        assert isinstance(source.reader, ProgressEntryReader)
        assert source.now().utcoffset() == timedelta(0)
        assert source.merged is False

    def test_the_two_result_texts_are_pinned(self) -> None:
        assert JournalProgressSource.HANDED_OFF_TEXT == "{count} files handed off"
        assert JournalProgressSource.WAITING_TEXT == "waiting"

    def test_read_gives_the_run_and_one_line_per_task_of_the_wave(self, tmp_path: Path) -> None:
        snapshot = a_source(a_healthy_run(tmp_path)).read()
        assert (snapshot.ticket_id, snapshot.title) == (TICKET, TITLE)
        assert (snapshot.wave, snapshot.waves) == (1, 2)
        assert (snapshot.integrated, snapshot.tasks) == (0, 3)
        assert snapshot.elapsed_s == 1800.0
        assert [(line.task_id, line.agent, line.tier) for line in snapshot.agents] == [
            ("K01", "test-writer", "-"),
            ("K02", "coder", "-"),
        ]

    def test_a_running_task_is_one_running_line_that_does_its_title(self, tmp_path: Path) -> None:
        snapshot = a_source(a_healthy_run(tmp_path)).read()
        (running,) = [line for line in snapshot.agents if line.state == AgentLineState.RUNNING]
        assert (running.task_id, running.doing, running.result) == ("K02", "Write two", "-")

    def test_a_handed_off_task_waits_and_counts_the_files_of_its_patch(self, tmp_path: Path) -> None:
        first = a_source(a_healthy_run(tmp_path)).read().agents[0]
        assert (first.state, first.doing) == (AgentLineState.WAITING, "waiting")
        assert first.result == "2 files handed off"

    def test_an_absolute_handoff_path_is_read_as_it_is(self, tmp_path: Path) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        patch = a_patch(recorder)
        start(recorder, clock, 1, "K01")
        end(recorder, clock, 2, "K01", JournalTaskState.HANDED_OFF, handoff=str(patch.resolve()))
        assert a_source(recorder).read().agents[0].result == "2 files handed off"

    def test_a_patch_removed_before_the_read_gives_a_dash_and_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        recorder = a_healthy_run(tmp_path)
        source = a_source(recorder)
        (recorder.location().parent / PATCH_NAME).unlink()
        with caplog.at_level(logging.WARNING):
            snapshot = source.read()
        assert [(line.task_id, line.result) for line in snapshot.agents] == [("K01", "-"), ("K02", "-")]
        assert snapshot.agents[1].state == AgentLineState.RUNNING
        assert [entry for entry in caplog.records if entry.levelno == logging.WARNING]

    @pytest.mark.parametrize(
        ("state", "line_state", "doing"),
        [
            (JournalTaskState.FAILED, AgentLineState.FAILED, "failed"),
            (JournalTaskState.BLOCKED, AgentLineState.WAITING, "waiting"),
        ],
    )
    def test_a_task_that_ended_without_a_patch_has_its_line(
        self, tmp_path: Path, state: JournalTaskState, line_state: AgentLineState, doing: str
    ) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        start(recorder, clock, 1, "K02")
        end(recorder, clock, 2, "K02", state)
        second = a_source(recorder).read().agents[1]
        assert (second.task_id, second.state, second.doing, second.result) == ("K02", line_state, doing, "-")

    @pytest.mark.parametrize(
        ("integrated", "wave", "lines"),
        [
            (["K01"], 1, ["K02"]),
            (["K01", "K02"], 2, ["K03"]),
            (["K01", "K02", "K03"], 2, []),
        ],
    )
    def test_the_wave_is_the_first_with_a_task_not_integrated(
        self, tmp_path: Path, integrated: List[str], wave: int, lines: List[str]
    ) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        for task_id in integrated:
            start(recorder, clock, 1, task_id)
            end(recorder, clock, 2, task_id, JournalTaskState.HANDED_OFF, handoff=PATCH_NAME)
            recorder.task_integrated(task_id)
        snapshot = a_source(recorder).read()
        assert snapshot.wave == wave
        assert snapshot.integrated == len(integrated)
        assert [line.task_id for line in snapshot.agents] == lines

    def test_elapsed_time_leaves_out_the_stopped_time(self, tmp_path: Path) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        record(recorder, clock, 0, JournalEventKind.LAUNCH)
        record(recorder, clock, 10, JournalEventKind.STOP)
        record(recorder, clock, 20, JournalEventKind.START)
        assert a_source(recorder).read().elapsed_s == 1200.0

    def test_elapsed_time_starts_at_a_task_started_before_the_first_launch(self, tmp_path: Path) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        start(recorder, clock, 0, "K01")
        record(recorder, clock, 5, JournalEventKind.LAUNCH)
        assert a_source(recorder).read().elapsed_s == 1800.0

    def test_elapsed_time_is_not_known_before_anything_started(self, tmp_path: Path) -> None:
        assert a_source(a_begun_recorder(tmp_path, [START])).read().elapsed_s is None

    def test_a_live_session_gives_live_evidence_with_no_row_time(self, tmp_path: Path) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        record(recorder, clock, 0, JournalEventKind.LAUNCH)
        start(recorder, clock, 1, "K01")
        start(recorder, clock, 1, "K02")
        end(recorder, clock, 2, "K02", JournalTaskState.FAILED)
        evidence = a_source(recorder).evidence()
        assert evidence is not None
        assert evidence.live is True
        assert [(agent.task_id, agent.failed) for agent in evidence.agents] == [("K01", False), ("K02", True)]
        assert [agent.last_row_at for agent in evidence.agents] == [None, None]

    def test_a_dead_session_is_not_live(self, tmp_path: Path) -> None:
        source = a_source(a_healthy_run(tmp_path), live=[])
        evidence = source.evidence()
        assert evidence is not None
        assert evidence.live is False
        assert source.status().state == RunWatchState.STOPPED

    def test_a_hand_stop_is_not_live_until_a_resume(self, tmp_path: Path) -> None:
        recorder = a_healthy_run(tmp_path)
        source = a_source(recorder)
        clock = [START]
        writer = a_recorder(tmp_path, clock)
        record(writer, clock, 15, JournalEventKind.STOP)
        stopped = source.evidence()
        record(writer, clock, 20, JournalEventKind.START)
        resumed = source.evidence()
        assert stopped is not None
        assert resumed is not None
        assert (stopped.live, resumed.live) == (False, True)

    @pytest.mark.parametrize(("stall_after_s", "state"), [(600, RunWatchState.STALLED), (1200, RunWatchState.LIVE)])
    def test_status_stalls_after_the_configured_silence(
        self, tmp_path: Path, stall_after_s: int, state: RunWatchState
    ) -> None:
        clock = [START]
        recorder = a_begun_recorder(tmp_path, clock)
        record(recorder, clock, 0, JournalEventKind.LAUNCH)
        changed_at(recorder, NOW - timedelta(seconds=700))
        source = a_source(recorder, config=OrchestratorConfig.model_validate({"stall-after-s": stall_after_s}))
        status = source.status()
        assert (status.ticket_id, status.state, status.silent_s) == (TICKET, state, 700.0)
        evidence = source.evidence()
        assert evidence is not None
        assert evidence.live is True

    def test_a_merged_run_is_merged_and_not_live(self, tmp_path: Path) -> None:
        source = a_source(a_healthy_run(tmp_path))
        source.merged = True
        assert source.status().state == RunWatchState.MERGED
        evidence = source.evidence()
        assert evidence is not None
        assert evidence.live is False

    @pytest.mark.parametrize("method", ["read", "evidence", "status"])
    def test_a_missing_journal_is_refused(self, tmp_path: Path, method: str) -> None:
        source = a_source(a_recorder(tmp_path, [START]))
        with pytest.raises(SEProgressSourceError):
            getattr(source, method)()

    @pytest.mark.parametrize("method", ["read", "evidence", "status"])
    def test_an_unreadable_journal_is_refused(self, tmp_path: Path, method: str) -> None:
        recorder = a_healthy_run(tmp_path)
        recorder.location().write_text("{", encoding="utf-8")
        with pytest.raises(SEProgressSourceError):
            getattr(a_source(recorder), method)()

    @pytest.mark.parametrize("method", ["read", "evidence", "status"])
    def test_a_journal_removed_between_two_reads_is_refused(self, tmp_path: Path, method: str) -> None:
        recorder = a_healthy_run(tmp_path)
        source = a_source(recorder)
        getattr(source, method)()
        recorder.location().unlink()
        with pytest.raises(SEProgressSourceError):
            getattr(source, method)()

    def test_a_reporter_prints_the_healthy_run_unchanged(
        self, tmp_path: Path, plain_kit: ConsoleKit, machine_meter: MachineMeter
    ) -> None:
        source = a_source(a_healthy_run(tmp_path))
        reporter = ProgressReporter(
            source,
            machine_meter,
            ProgressReportPrinter(plain_kit.console),
            clock=lambda: 0.0,
            judge=AgentStateJudge(now=lambda: NOW),
        )
        report = reporter.report_now()
        assert report.snapshot == source.read()
        lines = plain_kit.out.getvalue().splitlines()
        assert lines[0] == f"{TICKET} {TITLE}   wave 1 of 2   run 00:30:00   report 1"
        (first,) = [line for line in lines if line.startswith("K01")]
        (second,) = [line for line in lines if line.startswith("K02")]
        assert "waiting" in first
        assert "2 files handed off" in first
        assert "Write two" in second
        assert lines[-2].startswith("Agents 1 of")
        assert lines[-2].endswith("Integrated 0 of 3 tasks")
        assert lines[-1] == f"Reach: {TICKET} · call tickets-run {TICKET}"
