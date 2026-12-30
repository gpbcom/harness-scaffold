from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.definition.listing.helpers import a_project, entry_of, write_page
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe


class TestReleaseFlowListing:
    def _sample(self, tmp_path: Path) -> Path:
        root = a_project(tmp_path, merged=["T1.01", "T1.02"])
        write_page(root, ["| 1.0.0 | Alpha | P1 | |"])
        return root

    def test_a_flow_does_not_list_unless_asked(self, tmp_path: Path) -> None:
        assert ReleaseFlow(tmp_path).listing is False

    def test_an_agent_may_list_and_nothing_starts(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
        state: Callable[[Path], Dict[str, str]],
    ) -> None:
        root = self._sample(tmp_path)
        before = state(root)
        probe = probe_of(extra={"HSCAFFOLD_AGENT": "1"})
        host = StandInHost(credential_missing=True)
        flow = ReleaseFlow(root, listing=True, host=host, console=TerminalConsole(probe=probe))

        code = asyncio.run(flow.release())

        assert code == ExitCode.SUCCESS
        assert "reached" in entry_of(probe.output.getvalue(), "1.0.0").split()
        assert (host.started, host.followed, host.tagged) == ([], [], [])
        assert ReleaseFlow.CONFIRM_QUESTION not in probe.output.getvalue()
        assert state(root) == before

    def test_the_list_needs_no_host(self, tmp_path: Path, probe_of: Callable[..., TtyProbe]) -> None:
        probe = probe_of()
        flow = ReleaseFlow(self._sample(tmp_path), listing=True, console=TerminalConsole(probe=probe))

        code = asyncio.run(flow.release())

        assert code == ExitCode.SUCCESS
        assert flow.host is None
