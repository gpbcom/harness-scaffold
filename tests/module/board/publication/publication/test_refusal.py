from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, ClassVar, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.publication.exception import (
    SEPublicationBodyUnreadable,
    SEPublicationBranchRefused,
)
from hscaffold.module.board.publication.publication import BranchPublication
from tests.module.board.publication.publication.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe


class TestPublicationRefusals:
    UNTOUCHED: ClassVar[List[str]] = ["develop", "main"]

    def _publish(self, root: Path, probe: TtyProbe, host: StandInHost, body_file: Optional[Path] = None) -> int:
        flow = BranchPublication(root, body_file=body_file, host=host, console=TerminalConsole(probe=probe))
        return asyncio.run(flow.publish())

    @pytest.mark.parametrize("branch", ["main", "develop", "feature/tickets", "wip/x"])
    def test_a_branch_outside_the_gitflow_rule_is_refused_before_any_push(
        self,
        branch: str,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch(branch)
        host = StandInHost(project)

        with pytest.raises(SEPublicationBranchRefused) as error:
            self._publish(project, probe, host)

        assert branch in error.value.cause
        assert error.value.exit_code == ExitCode.USAGE
        assert host.calls == []
        assert remote_branches() == self.UNTOUCHED

    def test_a_detached_head_is_refused(
        self,
        project: Path,
        probe: TtyProbe,
        git: Callable[..., str],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        git(project, "switch", "-q", "--detach")
        host = StandInHost(project)

        with pytest.raises(SEPublicationBranchRefused) as error:
            self._publish(project, probe, host)

        assert error.value.exit_code == ExitCode.USAGE
        assert host.calls == []
        assert remote_branches() == self.UNTOUCHED

    @pytest.mark.parametrize("content", [None, b"\xff\xfe\xfa not UTF-8"])
    def test_a_body_file_that_cannot_be_read_is_refused_before_any_push(
        self,
        content: Optional[bytes],
        tmp_path: Path,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch("feature/own-work")
        body = tmp_path / "body.md"
        if content is not None:
            body.write_bytes(content)
        host = StandInHost(project)

        with pytest.raises(SEPublicationBodyUnreadable) as error:
            self._publish(project, probe, host, body_file=body)

        assert error.value.exit_code == ExitCode.USAGE
        assert host.calls == []
        assert remote_branches() == self.UNTOUCHED
