from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding
from hscaffold.module.rule.hook.check.failure.owner.owner import FailureOwnersReader
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.rule.hook.guard.ownership.helpers import Layout, a_layout, a_worktree, plan_folder
from tests.module.ticket.plan.helpers import a_task


class TestFailureOwnersReader:
    TICKET = "T1.01"

    @pytest.fixture
    def layout(self, tmp_path: Path) -> Layout:
        layout = a_layout(tmp_path)
        self._write_plan(layout, self.TICKET, ["src/a.py", "src/pkg"], ["src/c.py", "src/b.py"])
        return layout

    def _write_plan(self, layout: Layout, ticket: str, first: List[str], second: List[str]) -> None:
        TicketPlanFile(plan_folder(layout, ticket)).write(
            "A title",
            [
                a_task("K01", agent="test-writer", files=first),
                a_task("K02", agent="implementer", depends_on=["K01"], files=second),
            ],
        )

    def test_the_files_of_the_task_and_of_the_other_tasks_come_from_the_plan(self, layout: Layout) -> None:
        owners = FailureOwnersReader().read(a_worktree(layout, "K01", self.TICKET))

        assert owners is not None
        assert owners.own == ["src/a.py", "src/pkg"]
        assert owners.other_files == ["src/b.py", "src/c.py"]
        assert owners.open_tickets == []

    def test_the_files_of_another_open_ticket_come_from_its_plan(self, layout: Layout) -> None:
        self._write_plan(layout, "T1.02", ["src/e.py"], ["src/d.py"])

        owners = FailureOwnersReader().read(a_worktree(layout, "K01", self.TICKET))

        assert owners is not None
        assert owners.open_tickets == [TicketHolding(ticket="T1.02", files=["src/d.py", "src/e.py"])]

    @pytest.mark.parametrize(
        "folder",
        [
            "project",
            "elsewhere/T1.01-K01",
            ".project-hscaffold/notaworktree",
        ],
    )
    def test_a_folder_that_is_no_worker_worktree_reads_as_nothing(
        self, layout: Layout, folder: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        top = layout.checkout.parent / folder
        top.mkdir(parents=True, exist_ok=True)

        with caplog.at_level(logging.WARNING):
            assert FailureOwnersReader().read(top) is None

        assert logging.WARNING in [record.levelno for record in caplog.records]

    @pytest.mark.parametrize("content", [None, "# A plan with no json block\n", "```json\n{not json\n```\n"])
    def test_a_plan_that_cannot_be_read_reads_as_nothing(
        self, layout: Layout, content: Optional[str], caplog: pytest.LogCaptureFixture
    ) -> None:
        plan = TicketPlanFile(plan_folder(layout, self.TICKET))
        if content is None:
            plan.path.unlink()
        else:
            plan.path.write_text(content, encoding="utf-8")

        with caplog.at_level(logging.WARNING):
            assert FailureOwnersReader().read(a_worktree(layout, "K01", self.TICKET)) is None

        assert logging.WARNING in [record.levelno for record in caplog.records]
