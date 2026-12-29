from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from hscaffold.module.ticket.finish.fixup.exception import SETicketFixupNotFinished, SETicketFixupRefused
from tests.command.ticket.helpers import init_repository, task_file, write_plan
from tests.module.ticket.run.helpers import git

TICKET = "T1.01"


class TestTicketFixupCommand:
    def _changed_ticket(self, project: Path) -> str:
        write_plan(project, TICKET, approved=True)
        source = project / task_file(TICKET)
        source.parent.mkdir(parents=True)
        source.write_text("start\n", encoding="utf-8")
        init_repository(project)
        source.write_text("fixed\n", encoding="utf-8")
        return git(project, "log", "--all", "--oneline")

    def test_the_help_of_the_ticket_group_lists_fixup(self, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["ticket", "--help"])

        assert result.exit_code == 0, result.output
        assert re.search(r"^\W*fixup\s", result.output, re.MULTILINE), result.output

    def test_the_help_of_fixup_shows_its_options(self, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["ticket", "fixup", "--help"])

        assert result.exit_code == 0, result.output
        assert "--subject" in result.output
        assert "--dry-run" in result.output

    @pytest.mark.parametrize(
        ("arguments", "missing"),
        [
            ([TICKET, "src/t101/sample.py"], "--subject"),
            ([TICKET, "--subject", "Pin the clock"], "PATHS"),
        ],
    )
    def test_a_call_without_a_required_value_is_refused(
        self, invoke: Callable[[List[str]], Result], arguments: List[str], missing: str
    ) -> None:
        result = invoke(["ticket", "fixup", *arguments])

        assert result.exit_code == 2, result.output
        assert re.search(rf"Missing (option|argument) '{missing}", result.output), result.output

    def test_an_agent_is_refused_and_nothing_is_committed(
        self, project: Path, invoke: Callable[[List[str]], Result], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = self._changed_ticket(project)
        monkeypatch.setenv("HSCAFFOLD_AGENT", "1")

        result = invoke(["ticket", "fixup", TICKET, task_file(TICKET), "--subject", "Pin the clock"])

        assert result.exit_code != 0
        assert isinstance(result.exception, SETicketFixupRefused), result.exception
        assert git(project, "log", "--all", "--oneline") == log

    def test_a_ticket_never_finished_is_refused_as_merged_or_not_finished(
        self,
        project: Path,
        tmp_path: Path,
        invoke: Callable[[List[str]], Result],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)
        self._changed_ticket(project)
        origin = tmp_path / "origin.git"
        git(tmp_path, "init", "-q", "--bare", str(origin))
        git(project, "remote", "add", "origin", str(origin))
        git(project, "push", "-q", "origin", "develop")
        log = git(project, "log", "--all", "--oneline")

        result = invoke(["ticket", "fixup", TICKET, task_file(TICKET), "--subject", "Pin the clock"])

        assert result.exit_code != 0
        error = result.exception
        assert isinstance(error, SETicketFixupNotFinished), error
        assert "merged or not finished" in f"{error.cause} {error.action}"
        assert git(project, "log", "--all", "--oneline") == log
