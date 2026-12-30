from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from io import StringIO
from pathlib import Path
from typing import List, Optional, Set, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError, SEProgressWatchInvalid
from hscaffold.engine.orchestrator.run.progress.pull.source.source import PullRequestSource
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.engine.orchestrator.run.progress.watch.watch import ProgressWatch
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from tests.engine.orchestrator.run.progress.source.journal import helpers as journal
from tests.engine.orchestrator.run.progress.watch.helpers import a_console, a_sleep, flat, reporters_of
from tests.engine.orchestrator.run.progress.watch.pull_stand_in import PullRequestSourceStandIn
from tests.engine.orchestrator.run.progress.watch.scripted_source import ScriptedSource

LIVE = RunWatchState.LIVE
STALLED = RunWatchState.STALLED
ENDED = RunWatchState.ENDED


def a_watch(
    sources: List[JournalProgressSource],
    delays: List[float],
    pulls: Optional[PullRequestSource] = None,
    merged: Optional[Set[str]] = None,
    limit: int = 20,
) -> Tuple[ProgressWatch, StringIO]:
    console, out = a_console()

    async def read_merged() -> Set[str]:
        return set(merged or set())

    watch = ProgressWatch(
        reporters_of(sources, console),
        sources,
        console,
        pulls=pulls,
        merged=read_merged if merged is not None else None,
        sleep=a_sleep(delays, limit),
    )
    return watch, out


def warned(caplog: pytest.LogCaptureFixture) -> bool:
    return any(
        record.levelno == logging.WARNING and record.name.endswith("progress.watch.watch") for record in caplog.records
    )


class TestProgressWatch:
    def test_a_run_is_followed_until_it_ends(self, tmp_path: Path) -> None:
        delays: List[float] = []
        source = ScriptedSource(tmp_path, "T9.01", [LIVE, LIVE, ENDED])
        watch, out = a_watch([source], delays)
        asyncio.run(watch.execute())
        assert watch.rounds == 3
        assert delays == [120, 120]
        assert watch.exit_code is ExitCode.SUCCESS
        assert [status.state for status in watch.statuses] == [ENDED]
        assert [f"report {number}" in out.getvalue() for number in (1, 2, 3, 4)] == [True, True, True, False]
        assert out.getvalue().count("Scripted T9.01") == 3
        assert flat(out).count(ProgressWatch.OVER_TEXT) == 1

    def test_a_stalled_run_is_followed_and_said_stalled_each_round(self, tmp_path: Path) -> None:
        delays: List[float] = []
        source = ScriptedSource(tmp_path, "T9.01", [STALLED, STALLED, STALLED, ENDED], silent_s=1800.0)
        watch, out = a_watch([source], delays)
        asyncio.run(watch.execute())
        stalled = ProgressWatch.STALLED_TEXT.format(ticket="T9.01", minutes=30)
        assert watch.rounds == 4
        assert delays == [120, 120, 120]
        assert flat(out).count(stalled) == 3

    @pytest.mark.parametrize("state", [LIVE, STALLED])
    def test_the_watch_never_ends_while_a_run_is_live_or_stalled(self, tmp_path: Path, state: RunWatchState) -> None:
        delays: List[float] = []
        source = ScriptedSource(tmp_path, "T9.01", [state], silent_s=1800.0)
        watch, out = a_watch([source], delays, limit=5)
        with pytest.raises(TimeoutError):
            asyncio.run(watch.execute())
        assert watch.rounds == 5
        assert ProgressWatch.OVER_TEXT not in flat(out)

    def test_runs_stopped_merged_and_ended_end_the_watch_with_success(self, tmp_path: Path) -> None:
        delays: List[float] = []
        states = [RunWatchState.STOPPED, RunWatchState.MERGED, ENDED]
        sources = [ScriptedSource(tmp_path, f"T9.0{index}", [state]) for index, state in enumerate(states, 1)]
        watch, out = a_watch(list(sources), delays)
        asyncio.run(watch.execute())
        assert watch.rounds == 1
        assert delays == []
        assert watch.exit_code is ExitCode.SUCCESS
        assert [status.state for status in watch.statuses] == states
        assert all(f"Scripted T9.0{index}" in out.getvalue() for index in (1, 2, 3))

    def test_a_failed_run_ends_the_watch_with_failure(self, tmp_path: Path) -> None:
        delays: List[float] = []
        sources = [
            ScriptedSource(tmp_path, "T9.01", [LIVE, ENDED]),
            ScriptedSource(tmp_path, "T9.02", [RunWatchState.FAILED]),
        ]
        watch, _ = a_watch(list(sources), delays)
        asyncio.run(watch.execute())
        assert watch.rounds == 2
        assert watch.exit_code is ExitCode.FAILURE

    def test_a_source_that_cannot_give_its_status_is_left_out_and_counts_as_over(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        delays: List[float] = []
        gone = SEProgressSourceError("The journal is gone.", "Restart the run.")
        sources = [ScriptedSource(tmp_path, "T9.01", [gone]), ScriptedSource(tmp_path, "T9.02", [ENDED])]
        watch, out = a_watch(list(sources), delays)
        asyncio.run(watch.execute())
        assert watch.rounds == 1
        assert watch.exit_code is ExitCode.SUCCESS
        assert [status.ticket_id for status in watch.statuses] == ["T9.02"]
        assert "Scripted T9.01" not in out.getvalue()
        assert "Scripted T9.02" in out.getvalue()
        assert flat(out).count(ProgressWatch.OVER_TEXT) == 1
        assert warned(caplog)

    def test_each_source_is_told_whether_its_ticket_is_merged(self, tmp_path: Path) -> None:
        sources = [ScriptedSource(tmp_path, "T9.01", [ENDED]), ScriptedSource(tmp_path, "T9.02", [ENDED])]
        watch, _ = a_watch(list(sources), [], merged={"T9.02"})
        asyncio.run(watch.execute())
        assert [source.merged_seen for source in sources] == [[False], [True]]

    def test_a_conflicting_pull_request_is_said_to_conflict(self, tmp_path: Path) -> None:
        conflicting = PullRequestLine(ticket_id="T9.01", number=7, base="develop", passed=3, conflicts=True)
        mergeable = PullRequestLine(ticket_id="T9.02", number=8, base="develop", passed=2, failed=1)
        source = ScriptedSource(tmp_path, "T9.01", [ENDED])
        watch, out = a_watch([source], [], pulls=PullRequestSourceStandIn([conflicting, mergeable]))
        asyncio.run(watch.execute())
        assert "PR #7 of T9.01: conflicts with develop" in flat(out)
        assert "PR #8 of T9.02: 2 passed, 1 failed, 0 pending" in flat(out)

    def test_a_failing_pull_request_source_leaves_the_reports_printed(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        pulls = PullRequestSourceStandIn(fail=True)
        source = ScriptedSource(tmp_path, "T9.01", [LIVE, ENDED])
        watch, out = a_watch([source], [], pulls=pulls)
        asyncio.run(watch.execute())
        assert pulls.reads == 2
        assert out.getvalue().count("Scripted T9.01") == 2
        assert "PR #" not in out.getvalue()
        assert warned(caplog)

    @pytest.mark.parametrize(("reporter_count", "source_count"), [(1, 2), (2, 1)])
    def test_reporters_and_sources_that_do_not_match_are_refused(
        self,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
        reporter_count: int,
        source_count: int,
    ) -> None:
        console, _ = a_console()
        sources = [ScriptedSource(tmp_path, f"T9.0{index}", [ENDED]) for index in range(1, 3)]
        watch = ProgressWatch(reporters_of(sources[:reporter_count], console), sources[:source_count], console)
        with pytest.raises(SEProgressWatchInvalid):
            asyncio.run(watch.initialize())
        asyncio.run(watch.close())
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_initialize_arms_each_reporter(self, tmp_path: Path) -> None:
        console, _ = a_console()
        sources = [ScriptedSource(tmp_path, f"T9.0{index}", [ENDED]) for index in range(1, 3)]
        reporters = reporters_of(sources, console)
        asyncio.run(ProgressWatch(reporters, sources, console).initialize())
        assert all(reporter.last_report_at is not None for reporter in reporters)

    def test_the_configured_interval_is_slept(self, tmp_path: Path) -> None:
        delays: List[float] = []
        console, _ = a_console()
        source = ScriptedSource(tmp_path, "T9.01", [LIVE, ENDED])
        config = OrchestratorConfig.model_validate({"report-interval-s": 30})
        watch = ProgressWatch(reporters_of([source], console), [source], console, config=config, sleep=a_sleep(delays))
        asyncio.run(watch.execute())
        assert delays == [30]

    def test_a_run_inside_a_tool_call_of_30_minutes_is_followed_until_it_ends(self, tmp_path: Path) -> None:
        clock = [journal.START]
        recorder = journal.a_begun_recorder(tmp_path, clock)
        journal.record(recorder, clock, 0, JournalEventKind.LAUNCH)
        journal.start(recorder, clock, 0, "K01")
        journal.changed_at(recorder, journal.NOW - timedelta(minutes=30))
        source = journal.a_source(recorder)
        console, out = a_console()
        delays: List[float] = []

        async def sleep(delay_s: float) -> None:
            delays.append(delay_s)
            assert len(delays) < 5
            if len(delays) == 2:
                journal.record(recorder, clock, 31, JournalEventKind.END)

        watch = ProgressWatch(reporters_of([source], console), [source], console, sleep=sleep)
        asyncio.run(watch.execute())
        assert watch.rounds == 3
        assert [status.state for status in watch.statuses] == [ENDED]
        assert "is stalled" not in flat(out)
