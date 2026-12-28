from __future__ import annotations

from asyncio import run
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent
from hscaffold.module.ticket.exception import SETicketPlanInvalid, SETicketPlanNotApproved, SETicketPlanStale
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.e2e.parity.plan.conftest import ConsoleFactory, Planner, PlanWriter, TaskFactory, ToolFactory


class TestPlanApprovalParity:
    def test_a_plan_is_built_only_once_the_person_writes_the_approved_line(
        self, project: Path, task_of: TaskFactory, plan_of: PlanWriter, console_of: ConsoleFactory
    ) -> None:
        """Proves the parity row of ``TKT-3``."""
        plan = plan_of([task_of("K01")])
        gate = PlanApprovalGate(project, console_of()[0])
        with pytest.raises(SETicketPlanNotApproved):
            run(gate.check("T1.01"))
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        run(gate.check("T1.01"))
        assert any(event.startswith(gate.APPROVED_EVENT) for event in TicketProgressFile(plan.folder).events())

    def test_an_approval_is_void_once_the_task_graph_changes(
        self, project: Path, task_of: TaskFactory, plan_of: PlanWriter, console_of: ConsoleFactory
    ) -> None:
        """Proves the parity row of ``TKT-3``."""
        plan = plan_of([task_of("K01")])
        plan.approve()
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace('"title": "Task K01"', '"title": "Another"'), encoding="utf-8")
        with pytest.raises(SETicketPlanStale):
            run(PlanApprovalGate(project, console_of()[0]).check("T1.01"))
        assert not plan.approved()

    @pytest.mark.parametrize(("answer", "approved"), [("yes\n", True), ("no\n", False), ("", False)])
    def test_one_question_approves_the_awaiting_plans_of_a_group(
        self,
        repository: Path,
        task_of: TaskFactory,
        plan_of: PlanWriter,
        console_of: ConsoleFactory,
        answer: str,
        approved: bool,
    ) -> None:
        """Proves the parity rows of ``TKT-3`` and ``tickets-approve``."""
        plans = [plan_of([task_of("K01")], ticket_id) for ticket_id in ("T1.00", "T1.01")]
        console, stream = console_of(answer)
        code = run(TicketGroupApproval(repository, console=console).approve(["P1"]))
        assert code == ExitCode.SUCCESS
        assert [plan.approved() for plan in plans] == [approved, approved]
        assert stream.getvalue().count("Approve the plans of") == 1

    def test_an_agent_approves_no_plan(
        self, repository: Path, task_of: TaskFactory, plan_of: PlanWriter, console_of: ConsoleFactory
    ) -> None:
        """Proves the parity rows of ``TKT-3`` and ``tickets-approve``."""
        plan = plan_of([task_of("K01")])
        console, _ = console_of("yes\n", {"HSCAFFOLD_AGENT": "planner"})
        with pytest.raises(SEApprovalByAgent):
            run(TicketGroupApproval(repository, console=console).approve(["T1.01"]))
        assert not plan.approved()

    def test_a_plan_that_fails_its_check_is_named_and_left_awaiting(
        self, repository: Path, task_of: TaskFactory, plan_of: PlanWriter, console_of: ConsoleFactory
    ) -> None:
        """Proves the parity row of ``tickets-approve``."""
        plan = plan_of([task_of("K01", brief="Read [the page](docs/gone.md).")])
        console, stream = console_of("yes\n")
        code = run(TicketGroupApproval(repository, console=console).approve(["T1.01"]))
        assert code == ExitCode.FAILURE
        assert "docs/gone.md" in stream.getvalue()
        assert not plan.approved()

    def test_the_assumptions_of_the_agents_are_listed_for_the_person(
        self, project: Path, tool_of: ToolFactory, plan_ticket: Planner
    ) -> None:
        """Proves the parity row of ``TKT-8``."""
        printed = plan_ticket(tool_of(assumptions=True))
        listed = TicketProgressFile(project / "docs" / "tickets" / "T1.01").assumptions()
        for assumption in ("The sample has no screen.", "The sample is written in Python."):
            assert any(assumption in line for line in listed)
            assert assumption in printed

    def test_a_ticket_is_opened_planned_and_left_for_the_person(
        self, project: Path, tmp_path: Path, plan_ticket: Planner
    ) -> None:
        """Proves the parity row of ``.claude/workflows/ticket-plan.js``."""
        printed = plan_ticket()
        folder = project / "docs" / "tickets" / "T1.01"
        plan = TicketPlanFile(folder)
        assert (folder / "TICKET.md").is_file()
        assert [task.id for task in plan.tasks()] == ["K01", "K02", "K03"]
        assert not plan.approved()
        assert plan.awaiting_line() in plan.path.read_text(encoding="utf-8")
        assert "hscaffold ticket run T1.01" in printed
        assert not (project / "src").exists()
        calls = sorted(path.name for path in (tmp_path / "calls").iterdir())
        assert calls == ["planner-0.txt", "ticket-writer-0.txt"]

    def test_a_refused_plan_goes_back_to_the_planner_once_and_is_never_written(
        self, project: Path, tmp_path: Path, task_of: TaskFactory, tool_of: ToolFactory, plan_ticket: Planner
    ) -> None:
        """Proves the parity row of ``.claude/workflows/ticket-plan.js``."""
        cycle = [task_of("K01", depends_on=["K02"]), task_of("K02", depends_on=["K01"])]
        with pytest.raises(SETicketPlanInvalid):
            plan_ticket(tool_of(plans=[cycle]))
        assert len(list((tmp_path / "calls").glob("planner-*.txt"))) == 2
        assert not (project / "docs" / "tickets" / "T1.01" / "PLAN.md").exists()

    def test_the_planner_starts_with_its_facts_already_written(self, tmp_path: Path, plan_ticket: Planner) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/planning/planner_facts.py``."""
        plan_ticket()
        assert (tmp_path / "calls" / "planner-0.txt").read_text(encoding="utf-8") == "True"

    def test_the_facts_name_the_held_files_the_folders_and_the_prerequisites(
        self, project: Path, task_of: TaskFactory, plan_of: PlanWriter
    ) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/planning/planner_facts.py``."""
        base = task_of("K01", files=["src/sample/base.py"]).model_copy(update={"interface": "class Base: run()"})
        plan_of([base], "T1.00")
        plan_of([task_of("K01", files=["src/sample/base.py"])], "T1.02")
        (project / "src" / "sample").mkdir(parents=True)
        (project / "src" / "sample" / "base.py").write_text("", encoding="utf-8")
        row = Roadmap(project).find("T1.01")
        text = PlannerFacts(project, project / "docs" / "tickets").write(row).read_text(encoding="utf-8")
        assert "- T1.00: `src/sample/base.py`" in text
        assert "- `src/sample/base.py`: T1.00, T1.02" in text
        assert "- `src/sample`: 1 files" in text
        assert "class Base: run()" in text
