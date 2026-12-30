from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.ticket.run.run import TicketRun


class TestTicketRunVolume:
    def test_the_default_meter_reads_the_volume_of_the_folder_that_holds_the_worktrees(self, tmp_path: Path) -> None:
        run = TicketRun(tmp_path, "T1.01")

        assert run.limit.meter.temp_folder == WorktreeFolder(tmp_path, "T1.01").path

    def test_a_given_limit_is_kept_as_it_is(self, tmp_path: Path) -> None:
        limit = LimitGate(MachineMeter())

        run = TicketRun(tmp_path, "T1.01", limit=limit)

        assert run.limit is limit
