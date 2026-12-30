from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, List

from typer.testing import Result

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from tests.command.ticket.helpers import init_repository, task_file, write_plan

USAGE_TEXT = "Give --run with --stopped, and --run only with --stopped."


class TestTicketStatusCommand:
    def test_the_status_with_no_journal_says_that_no_run_has_one(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        init_repository(project)

        result = invoke(["ticket", "status"])

        assert result.exit_code == 0, result.output
        assert "No run has a journal." in result.output

    def test_a_run_stopped_by_hand_is_recorded_in_the_journal(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        write_plan(project, "T1.01", approved=True)
        init_repository(project)
        recorder = JournalRecorder(project / ".git", "T1.01")
        recorder.begin([task_file("T1.01")], [{"id": "K01", "title": "One", "brief": "Build K01."}])

        result = invoke(["ticket", "status", "--stopped", "--run", "T1.01", "--reason", "halted"])

        assert result.exit_code == 0, result.output
        journal = project / ".git" / "hscaffold" / "T1.01" / "state.json"
        events = json.loads(journal.read_text(encoding="utf-8"))["events"]
        assert [(event["kind"], event["by"], event["reason"]) for event in events] == [("stop", "person", "halted")]

    def test_a_stop_without_a_run_is_a_usage_error(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        init_repository(project)

        result = invoke(["ticket", "status", "--stopped"])

        assert result.exit_code == 2, result.output
        assert USAGE_TEXT in result.output

    def test_the_help_of_the_status_command_lists_its_options(self, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["ticket", "status", "--help"])

        assert result.exit_code == 0, result.output
        for option in ("--watch", "--stopped", "--run", "--reason"):
            assert option in result.output

    def test_the_help_of_the_status_command_offers_ticket_ids_only(self, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["ticket", "status", "--help"])

        assert result.exit_code == 0, result.output
        words = " ".join(result.output.replace("\u2502", " ").split())
        assert "Ids of the tickets" in words
        for offered in ("epics", "phases", "E2.1", "P2"):
            assert offered not in words
