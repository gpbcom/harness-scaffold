from __future__ import annotations

import asyncio
from pathlib import Path

from hscaffold.module.qa.replay.text.text import ReplayText
from tests.e2e.qa.replay.run.run.helpers import (
    BUILD,
    FINGERPRINT,
    SCENARIO_ID,
    TODAY,
    a_failing_attempt,
    a_passing_attempt,
    a_report,
    a_run,
    a_scenario,
    ledger_report,
)
from tests.e2e.qa.replay.run.run.stand_in_runner import StandInRunner


class TestOutcome:
    def test_a_failing_attempt_is_reproduced_and_its_failed_line_is_printed(self, project: Path) -> None:
        run = a_run(project, StandInRunner([a_failing_attempt()]), environment=True)

        asyncio.run(run.execute())

        evidence = f"qa/runs/replay-{FINGERPRINT}-1/response.txt"
        assert run.replay is not None
        assert run.replay.outcome.value == "reproduced"
        assert run.replay.failed_then == 0
        assert run.replay.evidence == [evidence]
        assert ReplayText.REPRODUCED.format(fingerprint=FINGERPRINT, build=BUILD) in run.lines
        assert ReplayText.FAILED_THEN.format(line=a_scenario().then[0]) in run.lines
        assert any(str(a_report().quote) in line for line in run.lines)
        assert ReplayText.EVIDENCE.format(path=evidence) in run.lines
        assert ReplayText.DEGRADED not in run.lines

    def test_a_reproduced_replay_is_recorded_on_the_finding_with_its_date_and_build(self, project: Path) -> None:
        run = a_run(project, StandInRunner([a_failing_attempt()]), environment=True)

        asyncio.run(run.execute())

        assert run.recorded is True
        assert run.quarantined is False
        assert ledger_report(project).replays == [run.replay]
        assert run.replay is not None
        assert run.replay.date == TODAY
        assert run.replay.build == BUILD
        assert run.replay.degraded is False

    def test_the_evidence_paths_are_sorted(self, project: Path) -> None:
        run = a_run(project, StandInRunner([a_failing_attempt(("b.txt", "a.txt"))]), environment=True)

        asyncio.run(run.execute())

        folder = f"qa/runs/replay-{FINGERPRINT}-1"
        assert run.folder == project / folder
        assert run.replay is not None
        assert run.replay.evidence == [f"{folder}/a.txt", f"{folder}/b.txt"]

    def test_evidence_of_a_folder_outside_the_project_is_kept_as_given(self, project: Path) -> None:
        run = a_run(project, StandInRunner([a_failing_attempt()]), environment=True, runs=project.parent / "outside")

        asyncio.run(run.execute())

        assert run.replay is not None
        assert run.replay.evidence == ["response.txt"]

    def test_two_runs_on_the_same_build_print_the_same_lines_and_record_two_entries(self, project: Path) -> None:
        first = a_run(project, StandInRunner([a_failing_attempt()]), environment=True)
        asyncio.run(first.execute())
        second = a_run(project, StandInRunner([a_failing_attempt()]), environment=True)

        asyncio.run(second.execute())

        renumbered = [line.replace(f"{FINGERPRINT}-1/", f"{FINGERPRINT}-2/") for line in first.lines]
        assert second.lines == renumbered
        assert ledger_report(project).replays == [first.replay, second.replay]

    def test_a_passing_attempt_is_not_reproduced_and_recorded(self, project: Path) -> None:
        run = a_run(project, StandInRunner([a_passing_attempt()]), environment=True)

        asyncio.run(run.execute())

        assert run.replay is not None
        assert run.replay.outcome.value == "not-reproduced"
        assert run.replay.failed_then is None
        assert ReplayText.NOT_REPRODUCED.format(build=BUILD) in run.lines
        assert run.recorded is True
        assert ledger_report(project).replays == [run.replay]

    def test_the_environment_is_restored_once_and_the_script_played_once(self, project: Path) -> None:
        runner = StandInRunner([a_failing_attempt(), a_passing_attempt()])
        run = a_run(project, runner, environment=True)

        asyncio.run(run.execute())

        assert runner.restores == 1
        assert runner.played == [SCENARIO_ID]
