from __future__ import annotations

# Standard library imports
import logging
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.model.engine.orchestrator.run.graph.task.exception import SEPlanTaskInvalidDependsOn
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.question.task.task import PlanTaskPrompt
from tests.module.ticket.plan.helpers import a_plan, a_task
from tests.module.ticket.plan.question.conftest import terminal


def answers(
    title: str = "Write the parser",
    agent: str = "implementer",
    depends_on: str = "",
    files: str = "src/parser.py",
    brief: str = "Parse the input.",
    done_when: str = "The parser passes its tests.",
) -> List[str]:
    return [title, agent, depends_on, files, brief, done_when]


def draft(lines: List[str], tasks: List[PlanTask], requirement: str = "AC-1") -> PlanTask:
    console, _ = terminal(lines)
    return PlanTaskPrompt(console).draft(tasks, requirement)


class TestPlanTaskPrompt:
    def test_the_answers_typed_in_order_give_the_next_task(self) -> None:
        task = draft(answers(depends_on="K01, K02"), a_plan(), "AC-1")
        assert task == PlanTask(
            id="K06",
            title="Write the parser",
            agent="implementer",
            depends_on=["K01", "K02"],
            files=["src/parser.py"],
            brief="Parse the input.",
            done_when="The parser passes its tests.",
            covers=["AC-1"],
        )

    def test_an_empty_dependency_line_gives_no_dependency(self) -> None:
        assert draft(answers(depends_on=""), a_plan()).depends_on == []

    def test_files_and_dependencies_are_split_on_commas_and_stripped(self) -> None:
        task = draft(answers(depends_on=" K01 ,K02 ", files=" src/a.py , src/b.py,tests/c.py "), a_plan())
        assert (task.depends_on, task.files) == (["K01", "K02"], ["src/a.py", "src/b.py", "tests/c.py"])

    def test_a_backslash_in_a_path_becomes_a_slash(self) -> None:
        assert draft(answers(files="src\\pkg\\a.py"), a_plan()).files == ["src/pkg/a.py"]

    @pytest.mark.parametrize(
        ("existing", "expected"),
        [
            ([], "K01"),
            (["K09"], "K10"),
            (["K01", "K05"], "K06"),
            (["K99"], "K100"),
        ],
    )
    def test_the_id_follows_the_highest_one_and_gaps_are_not_filled(self, existing: List[str], expected: str) -> None:
        assert draft(answers(), [a_task(task_id) for task_id in existing]).id == expected

    def test_an_agent_the_plan_may_not_use_is_asked_again(self) -> None:
        lines = ["Write the parser", "wizard", "doc-writer", "", "docs/a.md", "Write.", "It is written."]
        assert draft(lines, a_plan()).agent == "doc-writer"

    def test_a_dependency_that_is_no_task_id_is_refused(self) -> None:
        with pytest.raises(SEPlanTaskInvalidDependsOn):
            draft(answers(depends_on="first task"), a_plan())

    def test_input_that_ends_is_refused(self) -> None:
        with pytest.raises(SETerminalNonInteractiveError):
            draft(["Write the parser", "implementer"], a_plan())

    def test_the_tasks_given_are_left_unchanged(self) -> None:
        tasks = a_plan()
        before = [task.model_copy() for task in tasks]
        draft(answers(), tasks)
        assert tasks == before

    def test_nothing_typed_is_in_the_logs(self, caplog: pytest.LogCaptureFixture) -> None:
        secret = answers(title="zebra-title", files="src/zebra-file.py", brief="zebra-brief", done_when="zebra-done")
        with caplog.at_level(logging.DEBUG):
            draft(secret, a_plan())
        assert "zebra" not in caplog.text
