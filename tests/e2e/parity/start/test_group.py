from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.group.exception import SETicketGroupReferenceUnknown
from hscaffold.module.ticket.group.group import TicketGroup
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.e2e.parity.start.conftest import CommandRunner, ProjectFactory, RoadmapFactory
from tests.module.ticket.group.planning.helpers import a_console, merge_ticket, write_plan
from tests.module.ticket.plan.planning.helpers import adapter, an_answer, valid_tasks
from tests.module.ticket.run.helpers import git


class TestGroupParity:
    def _approved(self, root: Path, ticket_id: str) -> bool:
        return TicketPlanFile(root / "docs" / "tickets" / ticket_id).approved()

    @pytest.mark.parametrize("reference", ["P1", "E1.1"])
    def test_a_phase_or_an_epic_names_its_tickets_with_prerequisites_first_and_done_ones_left_out(
        self, roadmap_project: RoadmapFactory, reference: str
    ) -> None:
        """Proves the parity rows of ``TKT-20`` and ``.claude/scripts/tickets/tickets.py``."""
        root = roadmap_project({"T1.01": ["T1.02"], "T1.02": [], "T1.03": []})
        merge_ticket(root, "T1.03")
        group = TicketGroup(root)
        assert [row.id for row in group.members([reference])] == ["T1.02", "T1.01", "T1.03"]
        assert [row.id for row in asyncio.run(group.resolve([reference]))] == ["T1.02", "T1.01"]
        assert group.left_out == ["T1.03"]

    def test_a_group_is_planned_at_once_and_approved_once(self, roadmap_project: RoadmapFactory) -> None:
        """Proves the parity row of ``TKT-20``."""
        root = roadmap_project({"T1.01": [], "T1.02": []})
        console, stream = a_console("yes\n")
        worker = adapter(root, "log", [an_answer(valid_tasks())])
        planning = TicketGroupPlanning(root, console=console, adapter=worker)
        assert asyncio.run(planning.plan(["P1"])) == ExitCode.SUCCESS
        assert sorted(planning.planned) == ["T1.01", "T1.02"]
        approval = TicketGroupApproval(root, console=console)
        assert asyncio.run(approval.approve(["P1"])) == ExitCode.SUCCESS
        assert sorted(approval.approved) == ["T1.01", "T1.02"]
        assert stream.getvalue().count("Approve the plans of") == 1
        assert self._approved(root, "T1.01")
        assert self._approved(root, "T1.02")

    def test_the_command_line_approves_the_plans_of_a_group(
        self, roadmap_project: RoadmapFactory, command_line: CommandRunner
    ) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/tickets.py``."""
        root = roadmap_project({"T1.01": [], "T1.02": []})
        write_plan(root, "T1.01")
        write_plan(root, "T1.02")
        code, output = command_line(root, "ticket", "approve", "T1.01", "T1.02", answers="yes\n")
        assert code == ExitCode.SUCCESS, output
        assert self._approved(root, "T1.01")
        assert self._approved(root, "T1.02")

    @pytest.mark.xfail(
        strict=True, raises=SETicketGroupReferenceUnknown, reason="The engine lacks issue references in a group."
    )
    def test_an_issue_number_names_its_ticket(self, roadmap_project: RoadmapFactory) -> None:
        """Proves the parity row of ``TKT-20``."""
        root = roadmap_project({"T1.01": []})
        record = BoardRecord(roadmap_id="T1.01", kind=BoardItemKind.TICKET, title="Ticket T1.01", tool_id="12")
        BoardFile(root).write(BoardRegister(items=[record]))
        assert [row.id for row in TicketGroup(root).members(["#12"])] == ["T1.01"]

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="The engine lacks the pilot tickets of a phase.")
    def test_the_pilot_tickets_of_a_new_phase_are_listed(
        self, roadmap_project: RoadmapFactory, command_line: CommandRunner
    ) -> None:
        """Proves the parity row of ``TKT-20``."""
        root = roadmap_project({"T1.01": []})
        code, output = command_line(root, "ticket", "pilots", "P1")
        assert code == ExitCode.SUCCESS
        assert "T1.01" in output

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="The engine lacks a list of the open tickets.")
    def test_the_open_tickets_and_their_files_are_listed(
        self, planned_project: ProjectFactory, command_line: CommandRunner
    ) -> None:
        """Proves the parity row of ``tickets-list``."""
        root, _ = planned_project({"T1.01": ["src/a.py"]})
        code, output = command_line(root, "ticket", "list")
        assert code == ExitCode.SUCCESS
        assert "T1.01" in output

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="The engine lacks a command that sets up git hooks.")
    def test_the_git_hooks_of_a_clone_are_turned_on(
        self, roadmap_project: RoadmapFactory, command_line: CommandRunner
    ) -> None:
        """Proves the parity row of ``tickets-setup``."""
        root = roadmap_project({"T1.01": []})
        code, _ = command_line(root, "ticket", "setup")
        assert code == ExitCode.SUCCESS
        assert git(root, "config", "core.hooksPath")

    @pytest.mark.parametrize("name", ["done", "next", "watch"])
    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks the done, next and watch commands of a ticket."
    )
    def test_the_command_line_answers_for_a_ticket(
        self, planned_project: ProjectFactory, command_line: CommandRunner, name: str
    ) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/tickets.py``."""
        root, _ = planned_project({"T1.01": ["src/a.py"]})
        code, output = command_line(root, "ticket", name, "T1.01")
        assert code == ExitCode.SUCCESS, output
