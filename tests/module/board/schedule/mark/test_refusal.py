from __future__ import annotations

import io
from pathlib import Path

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.board.schedule.mark.mark import ScheduledMark
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from tests.module.ticket.approval.guard.helpers import a_config, a_host


class TestScheduledRefusal:
    @pytest.fixture(autouse=True)
    def unmarked(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Remove both marks, and have them restored afterwards whatever the code under test writes."""
        for name in ("HSCAFFOLD_AGENT", "HSCAFFOLD_SCHEDULED"):
            monkeypatch.setenv(name, "")
            monkeypatch.delenv(name)

    def _guard(self, root: Path) -> ApprovalGuard:
        """Build the guard whose console reads the environment of the process."""
        probe = ModeProbe(stdout=io.StringIO(), stdin=io.StringIO(""), non_interactive=True)
        return ApprovalGuard(root, a_config(root), console=TerminalConsole(probe=probe), adapter=a_host("ana"))

    def test_a_scheduled_run_is_refused_as_an_agent(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HSCAFFOLD_SCHEDULED", "1")
        ScheduledMark().apply()
        with pytest.raises(SEApprovalByAgent):
            self._guard(tmp_path).refuse_agent()

    def test_a_run_without_the_mark_is_not_refused(self, tmp_path: Path) -> None:
        ScheduledMark().apply()
        self._guard(tmp_path).refuse_agent()
