from __future__ import annotations

from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.module.ticket.group.exception import SETicketGroupReferenceUnknown
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.command.ticket.helpers import (
    TASK_FILE,
    WORKER_LOG,
    WORKER_SCRIPT,
    confirm,
    files_outside_git,
    init_repository,
    make_stale,
    marker,
    merge,
    write_plan,
    write_roadmap,
)
from tests.module.ticket.run.helpers import git, worktrees


class TestTicketGroupCommand:
    @pytest.fixture(autouse=True)
    def roadmap(self, project: Path, stand_in_claude: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        write_roadmap(project, {"T1.01": [], "T1.02": []})
        (stand_in_claude / "stand_in.py").write_text(WORKER_SCRIPT, encoding="utf-8")
        monkeypatch.setenv("WORKER_LOG", str(project.parent / WORKER_LOG))
        (project / "harness.yaml").write_text(
            (project / "harness.yaml").read_text(encoding="utf-8").replace("languages: [python]", "languages: []"),
            encoding="utf-8",
        )
        monkeypatch.setattr(
            MachineMeter,
            "read",
            lambda self: MachineReading(cpu_percent=1.0, memory_used_bytes=1, memory_total_bytes=100),
        )

    def _approved(self, project: Path, ticket_id: str) -> bool:
        return TicketPlanFile(project / "docs" / "tickets" / ticket_id).approved()

    def test_the_group_help_lists_approve(self, invoke: Callable[..., Result]) -> None:
        result = invoke(["ticket", "--help"])
        assert result.exit_code == 0
        assert "approve" in result.output

    def test_plan_with_plans_already_present_exits_zero_and_writes_nothing(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        write_plan(project, "T1.01")
        write_plan(project, "T1.02")
        init_repository(project)
        before = files_outside_git(project)
        result = invoke(["ticket", "plan", "T1.01", "T1.02"])
        assert result.exit_code == 0, result.output
        assert files_outside_git(project) == before

    @pytest.mark.parametrize("arguments", [["plan", "E9.9"], ["run", "P9"]])
    def test_an_unknown_reference_is_refused_names_it_and_creates_nothing(
        self, project: Path, invoke: Callable[..., Result], arguments: List[str]
    ) -> None:
        init_repository(project)
        before = files_outside_git(project)
        known = worktrees(project)
        result = invoke(["ticket", *arguments])
        assert isinstance(result.exception, SETicketGroupReferenceUnknown)
        assert arguments[1] in str(result.exception)
        assert files_outside_git(project) == before
        assert worktrees(project) == known

    def test_approve_with_yes_approves_the_passing_plans_and_exits_zero(self, project: Path) -> None:
        write_plan(project, "T1.01")
        write_plan(project, "T1.02")
        result = confirm(["ticket", "approve", "T1.01", "T1.02"], "yes")
        assert result.exit_code == 0, result.output
        assert self._approved(project, "T1.01")
        assert self._approved(project, "T1.02")

    def test_approve_with_no_approves_none(self, project: Path) -> None:
        write_plan(project, "T1.01")
        write_plan(project, "T1.02")
        confirm(["ticket", "approve", "T1.01", "T1.02"], "no")
        assert not self._approved(project, "T1.01")
        assert not self._approved(project, "T1.02")

    def test_approve_refuses_a_stale_plan_names_it_and_exits_one(self, project: Path) -> None:
        write_plan(project, "T1.01")
        make_stale(write_plan(project, "T1.02"), "T1.02")
        result = confirm(["ticket", "approve", "T1.01", "T1.02"], "yes")
        assert result.exit_code == 1
        assert "T1.02" in result.output
        assert self._approved(project, "T1.01")
        assert not self._approved(project, "T1.02")

    def test_run_of_two_references_leaves_a_done_ticket_out(self, project: Path) -> None:
        write_plan(project, "T1.01", approved=True)
        write_plan(project, "T1.02", approved=True)
        init_repository(project)
        merge(project, "T1.01")
        result = confirm(["ticket", "run", "T1.01", "T1.02"], "")
        assert result.exit_code == 0, result.output
        sent = (project.parent / WORKER_LOG).read_text(encoding="utf-8")
        assert marker("T1.02") in sent
        assert marker("T1.01") not in sent

    def test_run_of_one_ticket_id_keeps_its_earlier_behaviour(self, project: Path) -> None:
        write_plan(project, "T1.01", approved=True)
        init_repository(project)
        log = git(project, "log", "--oneline")
        result = confirm(["ticket", "run", "T1.01"], "")
        assert result.exit_code == 0, result.output
        assert marker("T1.01") in (project.parent / WORKER_LOG).read_text(encoding="utf-8")
        assert git(project, "log", "--oneline") == log

    def test_run_of_one_ticket_id_with_a_plan_not_approved_exits_one(self, project: Path) -> None:
        write_plan(project, "T1.01")
        init_repository(project)
        result = confirm(["ticket", "run", "T1.01"], "")
        assert result.exit_code == 1
        assert not (project / TASK_FILE).exists()
