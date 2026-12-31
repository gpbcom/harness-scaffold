from __future__ import annotations

from asyncio import run
from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.engine.orchestrator.run.graph.helpers import AGENT_ROLES
from tests.module.ticket.plan.planning.helpers import (
    TICKET,
    a_task,
    adapter,
    an_answer,
    log_folder,
    plan,
    planning,
    project,
    prompts,
    valid_tasks,
)
from tests.module.ticket.plan.question.conftest import terminal


class TestTicketPlanning:
    def test_the_plan_awaits_approval_and_its_tasks_validate_with_the_task_graph(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        plan(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        text = (folder / "PLAN.md").read_text(encoding="utf-8")
        assert text.splitlines()[0] == "**Plan:** 🟡 Awaiting approval"
        tasks = TicketPlanFile(folder).tasks()
        assert [task.id for task in tasks] == ["K01", "K02", "K03"]
        TaskGraph(tasks, AGENT_ROLES).validate()

    def test_the_command_returns_after_the_plan_view_and_creates_none_of_the_plans_files(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        assert TICKET in stream.getvalue()
        assert not (tmp_path / "tests" / "test_sample.py").exists()
        assert not (tmp_path / "src" / "sample.py").exists()
        assert not (tmp_path / "README.md").exists()
        assert not TicketPlanFile(folder).approved()

    def test_the_facts_file_is_written_before_the_planner_is_asked(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        plan(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        assert (folder / "tests-evidences" / "planner-facts.md").is_file()
        assert (log_folder(tmp_path, "log") / "planner-0.facts").read_text(encoding="utf-8") == "True"

    def test_the_progress_file_holds_the_written_event_and_the_planners_assumptions(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        answer = an_answer(valid_tasks(), ["Keep the most conservative option."])
        plan(tmp_path, adapter(tmp_path, "log", [answer]))
        progress = TicketProgressFile(folder)
        written = TicketPlanning.WRITTEN_EVENT.format(tasks=3, waves=3)
        assert written == "Plan written: 3 tasks, 3 waves"
        assert any(written in event for event in progress.events())
        assert "Keep the most conservative option." in progress.assumptions()

    def test_two_tasks_of_a_wave_on_one_file_end_in_two_waves_with_the_move_as_an_event(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        tasks = [
            a_task("K01", "test-writer", files=["tests/test_sample.py"]),
            a_task("K02", "implementer", ["K01"], ["src/sample.py"]),
            a_task("K03", "implementer", ["K01"], ["src/sample.py"]),
        ]
        plan(tmp_path, adapter(tmp_path, "log", [an_answer(tasks)]))
        waves = TicketPlanFile(folder).waves()
        assert [[task.id for task in wave] for wave in waves] == [["K01"], ["K02"], ["K03"]]
        assert any("K03 moved to a later wave" in event for event in TicketProgressFile(folder).events())

    def test_a_ticket_with_no_ticket_page_is_opened_first(self, tmp_path: Path) -> None:
        folder = project(tmp_path, ticket=None)
        plan(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        assert (folder / "TICKET.md").is_file()
        assert len(prompts(tmp_path, "log", "ticket-writer")) == 1
        assert (folder / "PLAN.md").is_file()

    def test_a_plan_awaiting_approval_is_shown_again_unchanged_and_with_no_agent_started(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        plan(tmp_path, adapter(tmp_path, "first", [an_answer(valid_tasks())]))
        before = (folder / "PLAN.md").read_bytes()
        flow, stream = planning(tmp_path, adapter(tmp_path, "second", [an_answer(valid_tasks())]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        assert (folder / "PLAN.md").read_bytes() == before
        assert prompts(tmp_path, "second", "planner") == []
        assert TICKET in stream.getvalue()

    def test_an_applied_answer_keeps_the_personal_variant_the_plan_records(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        plan(tmp_path, adapter(tmp_path, "first", [an_answer(valid_tasks())]))
        written = TicketPlanFile(folder)
        part = VariantPart(kind=VariantPartKind.RULE, name="my-rule", hash="sha256:" + "c" * 64)
        written.write_variant(PersonalVariant(parts=[part]))
        lines, digest = written.variant_lines(), written.variant_digest()
        console, _ = terminal(["add-covers", "K02", "yes"], True)
        tool = adapter(tmp_path, "second", [an_answer(valid_tasks())])
        assert run(TicketPlanning(tmp_path, console=console, adapter=tool).plan(TICKET)) == ExitCode.SUCCESS
        assert written.tasks()[1].covers
        assert written.variant_lines() == lines
        assert written.variant_digest() == digest
