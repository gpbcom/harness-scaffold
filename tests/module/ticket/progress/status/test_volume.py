from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.ticket.progress.status.status import TicketStatus


class TestTicketStatusVolume:
    def test_the_default_meter_reads_the_volume_of_the_folder_that_holds_the_worktrees(self, tmp_path: Path) -> None:
        status = TicketStatus(tmp_path)

        assert status.meter.temp_folder == WorktreeFolder(tmp_path, "T1.01").path

    def test_a_given_meter_is_kept_as_it_is(self, tmp_path: Path) -> None:
        meter = MachineMeter()

        status = TicketStatus(tmp_path, meter=meter)

        assert status.meter is meter
