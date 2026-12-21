from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.question.review.review import PlanQuestionReview
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.plan.helpers import a_task
from tests.module.ticket.plan.question.review.helpers import (
    DATA_MODEL_PAGE,
    REQUIREMENT,
    a_project,
    run_review,
    storage_tasks,
)

SECRET = "zebra-secret-reason"


class TestPlanQuestionReviewAnswer:
    def test_add_covers_then_the_task_then_yes_writes_the_requirement_into_covers(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        result, output, _ = run_review(tmp_path, folder, ["add-covers", "K02", "yes"])
        plan = TicketPlanFile(folder)
        assert result is True
        assert plan.tasks()[1].covers == [REQUIREMENT]
        assert (folder / "PLAN.md").read_text(encoding="utf-8").splitlines()[0] == plan.awaiting_line()
        assert plan.current()
        assert f"K02 covers {REQUIREMENT}." in output
        assert (
            PlanQuestionReview.APPLIED_EVENT.format(key=f"requirement {REQUIREMENT}", edit=f"K02 covers {REQUIREMENT}.")
            in TicketProgressFile(folder).events()
        )

    @pytest.mark.parametrize("reply", ["no", ""])
    def test_add_covers_without_a_yes_leaves_the_plan_unchanged(self, tmp_path: Path, reply: str) -> None:
        folder = a_project(tmp_path)
        before = (folder / "PLAN.md").read_bytes()
        result, output, _ = run_review(tmp_path, folder, ["add-covers", "K02", reply])
        assert result is False
        assert (folder / "PLAN.md").read_bytes() == before
        assert PlanQuestionReview.UNCHANGED in output
        assert TicketProgressFile(folder).events() == []

    def test_add_task_adds_the_task_the_person_describes(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        lines = [
            "add-task",
            "Cover the rule",
            "test-writer",
            "",
            "tests/new_rule.py",
            "Test the rule.",
            "It passes.",
            "yes",
        ]
        result, _, _ = run_review(tmp_path, folder, lines)
        tasks = TicketPlanFile(folder).tasks()
        assert result is True
        assert len(tasks) == 3
        added = tasks[-1]
        assert added.title == "Cover the rule"
        assert added.agent == "test-writer"
        assert added.files == ["tests/new_rule.py"]
        assert added.covers == [REQUIREMENT]

    def test_an_added_code_task_that_depends_on_no_tests_task_is_refused_with_a_warning(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        before = (folder / "PLAN.md").read_bytes()
        lines = ["add-task", "Build the rule", "implementer", "", "src/new_rule.py", "Build it.", "It works.", "yes"]
        result, output, _ = run_review(tmp_path, folder, lines)
        assert result is False
        assert "The answer cannot be applied" in output
        assert PlanQuestionReview.UNCHANGED in output
        assert (folder / "PLAN.md").read_bytes() == before

    def test_change_file_adds_the_path_to_the_files_of_the_task(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(), requirements=[])
        result, _, _ = run_review(tmp_path, folder, ["change-file", DATA_MODEL_PAGE, "yes"])
        tasks = {task.id: task for task in TicketPlanFile(folder).tasks()}
        assert result is True
        assert DATA_MODEL_PAGE in tasks["K02"].files
        first = (folder / "PLAN.md").read_text(encoding="utf-8").splitlines()[0]
        assert first == TicketPlanFile(folder).awaiting_line()

    def test_change_file_takes_the_page_found_when_the_line_is_empty(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(), requirements=[])
        result, _, _ = run_review(tmp_path, folder, ["change-file", "", "yes"])
        assert result is True
        assert DATA_MODEL_PAGE in TicketPlanFile(folder).tasks()[1].files

    def test_a_file_shared_in_one_wave_moves_the_later_task(self, tmp_path: Path) -> None:
        tasks = [*storage_tasks(), a_task("K03", agent="implementer", depends_on=["K01"], files=["src/other.py"])]
        folder = a_project(tmp_path, tasks, requirements=[])
        result, output, _ = run_review(tmp_path, folder, ["change-file", "src/other.py", "yes"])
        after = {task.id: task for task in TicketPlanFile(folder).tasks()}
        assert result is True
        assert "K02" in after["K03"].depends_on
        assert "src/other.py" in after["K02"].files
        assert "K03" in output

    def test_with_several_tasks_at_cause_the_person_chooses_one(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(2), requirements=[])
        result, _, _ = run_review(tmp_path, folder, ["change-file", "K03", DATA_MODEL_PAGE, "yes"])
        tasks = {task.id: task for task in TicketPlanFile(folder).tasks()}
        assert result is True
        assert DATA_MODEL_PAGE in tasks["K03"].files
        assert DATA_MODEL_PAGE not in tasks["K02"].files

    def test_keep_with_a_reason_and_yes_records_it_in_progress_and_is_not_asked_again(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        before = (folder / "PLAN.md").read_bytes()
        result, _, _ = run_review(tmp_path, folder, ["keep", "Covered by another ticket", "yes"])
        assert result is False
        assert (folder / "PLAN.md").read_bytes() == before
        assert (
            PlanQuestionReview.KEPT_EVENT.format(key=f"requirement {REQUIREMENT}", reason="Covered by another ticket")
            in TicketProgressFile(folder).events()
        )
        second, output, _ = run_review(tmp_path, folder, [])
        assert second is False
        assert output == ""

    def test_keep_with_no_records_nothing(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        result, output, _ = run_review(tmp_path, folder, ["keep", "A reason", "no"])
        assert result is False
        assert TicketProgressFile(folder).events() == []
        assert PlanQuestionReview.UNCHANGED in output

    def test_other_changes_nothing_and_says_so(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        before = (folder / "PLAN.md").read_bytes()
        progress = (folder / "PROGRESS.md").read_bytes()
        result, output, _ = run_review(tmp_path, folder, ["other", "Something else", "yes"])
        assert result is False
        assert PlanQuestionReview.UNCHANGED in output
        assert (folder / "PLAN.md").read_bytes() == before
        assert (folder / "PROGRESS.md").read_bytes() == progress

    @pytest.mark.parametrize(
        "lines",
        [["keep", SECRET, "yes"], ["other", SECRET], ["keep", SECRET, "no"]],
    )
    def test_the_typed_reason_is_not_in_the_logs(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, lines: List[str]
    ) -> None:
        folder = a_project(tmp_path)
        with caplog.at_level("DEBUG"):
            run_review(tmp_path, folder, lines)
        assert SECRET not in caplog.text
