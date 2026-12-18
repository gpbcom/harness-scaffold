from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from tests.module.ticket.plan.planning.helpers import (
    TICKET,
    a_task,
    adapter,
    an_answer,
    planning,
    project,
    prompts,
    valid_tasks,
)
from tests.module.ticket.plan.question.conftest import terminal

QUESTION = "clarification (plan)"
COVERED = "UC-F5-01"
RULE = "- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task."  # noqa: E501


def covering_tasks() -> List[Dict[str, JsonValue]]:
    """Give the valid plan, its second task covering the requirement of the sample ticket."""
    tasks = valid_tasks()
    tasks[1]["covers"] = [COVERED]
    return tasks


def risky_tasks() -> List[Dict[str, JsonValue]]:
    """Give a plan that changes storage and an image, covers nothing and changes no page."""
    return [
        a_task("K01", "test-writer", files=["tests/test_sample.py"]),
        a_task("K02", "implementer", ["K01"], ["src/sample/migrations/0001_init.py", "Dockerfile"]),
    ]


class TestPlanningQuestions:
    def test_an_uncovered_requirement_is_a_warning_after_the_plan_view_with_no_terminal(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        text = stream.getvalue()
        assert f"{QUESTION} No task covers {COVERED}." in text
        assert text.index("Plan: AWAITING APPROVAL") < text.index(QUESTION)
        assert (folder / "PLAN.md").read_text(encoding="utf-8").splitlines()[0] == "**Plan:** 🟡 Awaiting approval"

    def test_a_plan_that_covers_the_requirement_prints_no_question(self, tmp_path: Path) -> None:
        project(tmp_path)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [an_answer(covering_tasks())]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        assert QUESTION not in stream.getvalue()

    def test_three_findings_are_three_warnings_and_the_exit_code_is_success(self, tmp_path: Path) -> None:
        project(tmp_path)
        page = tmp_path / "docs" / "specs" / "02-functional" / "f01-sample" / "data" / "e-f1-01-thing.md"
        page.parent.mkdir(parents=True)
        page.write_text("# E-F1-01 Thing\n", encoding="utf-8")
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [an_answer(risky_tasks())]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        text = stream.getvalue()
        assert text.count(QUESTION) == 3
        assert f"No task covers {COVERED}." in text
        assert (
            "K02 changes storage (src/sample/migrations/0001_init.py) and no task changes the data model page." in text
        )
        assert "K02 changes an image or a chart (Dockerfile) and no task changes the Compose file." in text

    def test_answering_add_covers_a_task_and_yes_rewrites_the_plan_and_shows_it_again(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        console, stream = terminal(["add-covers", "K02", "yes"])
        flow = TicketPlanning(tmp_path, console=console, adapter=adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        plan = TicketPlanFile(folder)
        assert COVERED in {item for task in plan.tasks() if task.id == "K02" for item in task.covers}
        assert not plan.approved()
        assert stream.getvalue().count("Plan: AWAITING APPROVAL") == 2

    def test_planning_again_while_the_plan_awaits_approval_raises_the_question_with_no_agent_started(
        self, tmp_path: Path
    ) -> None:
        project(tmp_path)
        first, _ = planning(tmp_path, adapter(tmp_path, "first", [an_answer(valid_tasks())]))
        run(first.plan(TICKET))
        console, stream = terminal([], interactive=False)
        second = TicketPlanning(tmp_path, console=console, adapter=adapter(tmp_path, "second", [an_answer([])]))
        assert run(second.plan(TICKET)) == ExitCode.SUCCESS
        assert f"{QUESTION} No task covers {COVERED}." in stream.getvalue()
        assert prompts(tmp_path, "second", "planner") == []

    def test_a_question_kept_with_a_reason_is_not_raised_by_the_next_call(self, tmp_path: Path) -> None:
        project(tmp_path)
        console, _ = terminal(["keep", "The sample needs no task.", "yes"])
        first = TicketPlanning(
            tmp_path, console=console, adapter=adapter(tmp_path, "first", [an_answer(valid_tasks())])
        )
        run(first.plan(TICKET))
        console, stream = terminal([], interactive=False)
        second = TicketPlanning(tmp_path, console=console, adapter=adapter(tmp_path, "second", [an_answer([])]))
        assert run(second.plan(TICKET)) == ExitCode.SUCCESS
        assert QUESTION not in stream.getvalue()

    def test_the_planners_prompt_asks_for_the_requirement_ids_in_covers(self, tmp_path: Path) -> None:
        project(tmp_path)
        planning_flow, _ = planning(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        run(planning_flow.plan(TICKET))
        assert RULE in prompts(tmp_path, "log", "planner")[0]
