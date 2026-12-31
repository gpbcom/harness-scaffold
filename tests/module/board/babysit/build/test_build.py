from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.module.board.babysit.build.build import FixBuild
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_console, a_task, worktrees, write_approved_plan


class TestFixBuild:
    def _repository(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path / "checkout")

    def test_a_plan_not_approved_gives_its_cause_and_makes_no_worktree(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        plan = write_approved_plan(root, [a_task("K01")], approved=False)
        before = worktrees(root)
        message = asyncio.run(FixBuild(root, console=a_console()).build(TICKET))
        assert message == f"The plan of {TICKET} is not approved."
        assert worktrees(root) == before
        assert not plan.approved()

    def test_a_ticket_without_a_plan_gives_its_cause_and_makes_no_worktree(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        before = worktrees(root)
        message = asyncio.run(FixBuild(root, console=a_console()).build(TICKET))
        assert message == f"The ticket {TICKET} has no plan."
        assert worktrees(root) == before
