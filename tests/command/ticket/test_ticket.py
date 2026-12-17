from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict

import typer
from typer.testing import Result

from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.ticket.ticket import TicketCommand
from hscaffold.module.ticket.exception import SETicketItemUnknown, SETicketPlanNotApproved


class TestTicketCommand:
    def _output(self, result: Result) -> str:
        return result.output.replace("\\", "/")

    def test_the_ticket_command_is_a_lifecycle_command(self) -> None:
        assert isinstance(TicketCommand(), LifecycleCommand)
        assert TicketCommand.NAME == "ticket"

    def test_the_callback_is_the_bound_plan_ticket(self) -> None:
        command = TicketCommand()
        assert command.callback() == command.plan_ticket

    def test_register_adds_a_group_named_ticket_with_its_help(self) -> None:
        app = typer.Typer(add_completion=False)
        TicketCommand().register(app)
        groups = {group.name: group for group in app.registered_groups}
        assert "ticket" in groups
        assert groups["ticket"].help == TicketCommand.HELP

    def test_the_group_help_lists_open_plan_and_run(self, invoke: Callable[..., Result]) -> None:
        result = invoke(["ticket", "--help"])
        assert result.exit_code == 0
        for expected in ("open", "plan", "run"):
            assert expected in result.output

    def test_open_writes_the_ticket_and_prints_its_path_and_the_next_command(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        result = invoke(["ticket", "open", "T1.01"])
        assert result.exit_code == 0
        assert (project / "docs" / "tickets" / "T1.01" / "TICKET.md").is_file()
        assert "docs/tickets/T1.01/TICKET.md" in self._output(result)
        assert "hscaffold ticket plan T1.01" in self._output(result)

    def test_the_ticket_links_the_items_its_row_names(self, project: Path, invoke: Callable[..., Result]) -> None:
        assert invoke(["ticket", "open", "T1.01"]).exit_code == 0
        text = (project / "docs" / "tickets" / "T1.01" / "TICKET.md").read_text(encoding="utf-8")
        assert "UC-F1-01" in text
        assert "BR-F1-01" in text

    def test_a_second_open_changes_no_file(
        self, invoke: Callable[..., Result], snapshot: Callable[[], Dict[str, bytes]]
    ) -> None:
        assert invoke(["ticket", "open", "T1.01"]).exit_code == 0
        before = snapshot()
        assert invoke(["ticket", "open", "T1.01"]).exit_code == 0
        assert snapshot() == before

    def test_open_on_a_row_that_cites_an_unknown_item_fails_and_writes_no_ticket(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        result = invoke(["ticket", "open", "T1.02"])
        assert result.exit_code != 0
        assert isinstance(result.exception, SETicketItemUnknown)
        assert result.exception.exit_code == 1
        assert "UC-F1-99" in str(result.exception)
        assert not (project / "docs" / "tickets" / "T1.02" / "TICKET.md").exists()

    def test_plan_writes_the_plan_awaiting_approval_and_prints_its_view(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        result = invoke(["ticket", "plan", "T1.01"])
        assert result.exit_code == 0
        plan = (project / "docs" / "tickets" / "T1.01" / "PLAN.md").read_text(encoding="utf-8")
        assert plan.startswith("**Plan:** \U0001f7e1 Awaiting approval")
        assert "K01" in result.output
        assert "hscaffold ticket run T1.01" in result.output

    def test_run_on_a_plan_not_approved_fails_and_creates_nothing(
        self, invoke: Callable[..., Result], snapshot: Callable[[], Dict[str, bytes]]
    ) -> None:
        assert invoke(["ticket", "plan", "T1.01"]).exit_code == 0
        before = snapshot()
        result = invoke(["ticket", "run", "T1.01"])
        assert result.exit_code != 0
        assert isinstance(result.exception, SETicketPlanNotApproved)
        assert result.exception.exit_code == 1
        assert snapshot() == before
