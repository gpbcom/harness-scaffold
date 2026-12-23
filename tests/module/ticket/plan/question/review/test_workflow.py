from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.question.review.review import PlanQuestionReview
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.plan.question.review.helpers import REQUIREMENT, TITLE, a_project, covering_tasks, run_review


class TestPlanQuestionReviewWorkflow:
    @pytest.mark.parametrize("name", ["quick", "thorough"])
    def test_an_applied_answer_keeps_the_pack_the_plan_records(self, tmp_path: Path, name: str) -> None:
        folder = a_project(tmp_path)
        plan = TicketPlanFile(folder)
        plan.write(TITLE, covering_tasks(), WorkflowPackFile().read(name))
        recorded = plan.workflow()
        result, _, _ = run_review(tmp_path, folder, ["add-covers", "K02", "yes"])
        assert result is True
        assert plan.tasks()[1].covers == [REQUIREMENT]
        assert plan.workflow() == recorded

    def test_an_applied_answer_adds_no_pack_to_a_plan_that_records_none(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        result, _, _ = run_review(tmp_path, folder, ["add-covers", "K02", "yes"])
        assert result is True
        assert TicketPlanFile(folder).workflow() is None

    def test_a_recorded_pack_that_cannot_be_used_leaves_the_plan_unchanged(self, tmp_path: Path) -> None:
        folder = a_project(tmp_path)
        pack = WorkflowPackFile().read("quick").model_copy(update={"name": "gone"})
        TicketPlanFile(folder).write(TITLE, covering_tasks(), pack)
        before = (folder / "PLAN.md").read_bytes()
        result, output, _ = run_review(tmp_path, folder, ["add-covers", "K02", "yes"])
        assert result is False
        assert "The answer cannot be applied" in output
        assert PlanQuestionReview.UNCHANGED in output
        assert (folder / "PLAN.md").read_bytes() == before
        assert TicketProgressFile(folder).events() == []
