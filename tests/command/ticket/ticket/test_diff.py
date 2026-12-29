from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, List

from typer.testing import Result

from hscaffold.module.ticket.exception import SETicketIdInvalid
from tests.command.ticket.helpers import init_repository, task_file, write_plan

OWN_CHANGE = "own-change-marker"
OTHER_CHANGE = "other-change-marker"


class TestTicketDiffCommand:
    def test_the_diff_prints_the_change_of_an_own_file_and_not_of_another_tickets_file(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        for ticket_id in ("T1.01", "T1.02"):
            write_plan(project, ticket_id, approved=True)
            source = project / task_file(ticket_id)
            source.parent.mkdir(parents=True)
            source.write_text("start\n", encoding="utf-8")
        init_repository(project)
        (project / task_file("T1.01")).write_text(OWN_CHANGE + "\n", encoding="utf-8")
        (project / task_file("T1.02")).write_text(OTHER_CHANGE + "\n", encoding="utf-8")

        result = invoke(["ticket", "diff", "T1.01"])

        assert result.exit_code == 0, result.output
        assert f"+{OWN_CHANGE}" in result.output
        assert OTHER_CHANGE not in result.output
        assert task_file("T1.02") not in result.output

    def test_an_invalid_ticket_id_is_refused(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        init_repository(project)

        result = invoke(["ticket", "diff", "not-a-ticket"])

        assert result.exit_code != 0
        assert isinstance(result.exception, SETicketIdInvalid)

    def test_the_help_of_the_ticket_group_lists_diff(self, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["ticket", "--help"])

        assert result.exit_code == 0, result.output
        assert re.search(r"^\W*diff\s", result.output, re.MULTILINE), result.output
