from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.plan.question.review.helpers import (
    REQUIREMENT,
    a_project,
    approve,
    run_review,
    storage_tasks,
    unread,
)

WARNING = "clarification (plan) "


class TestPlanQuestionReviewUnattended:
    def test_without_a_terminal_each_question_is_one_warning_and_nothing_changes(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(), [REQUIREMENT, "BR-F5-01"])
        plan = (folder / "PLAN.md").read_bytes()
        progress = (folder / "PROGRESS.md").read_bytes()
        result, output, console = run_review(tmp_path, folder, ["add-covers", "K02", "yes"], interactive=False)
        assert result is False
        assert output.count(WARNING) == 3
        assert (folder / "PLAN.md").read_bytes() == plan
        assert (folder / "PROGRESS.md").read_bytes() == progress
        assert unread(console) == "add-covers\nK02\nyes\n"

    def test_a_plan_with_nothing_to_ask_prints_nothing(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, requirements=[])
        result, output, _ = run_review(tmp_path, folder, [], interactive=False)
        assert result is False
        assert output == ""

    def test_a_plan_with_nothing_to_ask_prints_nothing_with_a_terminal_too(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, requirements=[])
        result, output, _ = run_review(tmp_path, folder, [])
        assert result is False
        assert output == ""

    def test_an_approved_plan_only_gets_warnings_even_with_a_terminal(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(), [REQUIREMENT])
        approve(folder)
        plan = (folder / "PLAN.md").read_bytes()
        progress = (folder / "PROGRESS.md").read_bytes()
        result, output, console = run_review(tmp_path, folder, ["keep", "A reason", "yes"])
        assert result is False
        assert output.count(WARNING) == 2
        assert (folder / "PLAN.md").read_bytes() == plan
        assert (folder / "PROGRESS.md").read_bytes() == progress
        assert TicketPlanFile(folder).approved()
        assert unread(console) == "keep\nA reason\nyes\n"

    def test_input_that_ends_in_the_middle_warns_for_each_question_left(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(), [REQUIREMENT, "BR-F5-01"])
        plan = (folder / "PLAN.md").read_bytes()
        result, output, _ = run_review(tmp_path, folder, ["keep"])
        assert result is False
        assert output.count(WARNING) == 3
        assert (folder / "PLAN.md").read_bytes() == plan
        assert TicketProgressFile(folder).events() == []

    def test_input_that_ends_after_a_written_answer_keeps_it_and_warns_for_the_rest(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path, storage_tasks(), [REQUIREMENT])
        result, output, _ = run_review(tmp_path, folder, ["add-covers", "K02", "yes", "keep"])
        assert result is True
        assert output.count(WARNING) == 1
        assert TicketPlanFile(folder).tasks()[1].covers == [REQUIREMENT]

    @pytest.mark.parametrize("interactive", [True, False])
    def test_a_review_never_writes_the_approval_line(self, tmp_path: Path, interactive: bool) -> None:
        folder = a_project(tmp_path)
        run_review(tmp_path, folder, ["add-covers", "K02", "yes"], interactive)
        assert not TicketPlanFile(folder).approved()
