from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.module.board.publication.publication import BranchPublication
from tests.module.lifecycle.tty import TtyProbe


class TestPublicationOnPlainGit:
    def _publish(self, root: Path, probe: TtyProbe) -> int:
        host = PlainGitAdapter(GitConfig(host=GitHost.PLAIN), root=root)
        flow = BranchPublication(root, host=host, console=TerminalConsole(probe=probe))
        return asyncio.run(flow.publish())

    def test_the_branch_is_pushed_and_the_merge_commands_are_printed(
        self,
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch("feature/own-work")

        code = self._publish(project, probe)

        assert code == ExitCode.SUCCESS
        assert "feature/own-work" in remote_branches()
        text = words()
        assert "No pull request" in text
        assert "merges feature/own-work into develop." in text
        assert "git switch develop" in text
        assert "git merge --no-ff feature/own-work" in text

    def test_without_a_remote_nothing_is_pushed_and_the_run_succeeds(
        self,
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        git: Callable[..., str],
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch("feature/own-work")
        git(project, "remote", "remove", "origin")

        code = self._publish(project, probe)

        assert code == ExitCode.SUCCESS
        assert remote_branches() == ["develop", "main"]
        text = words()
        assert "Nothing is pushed" in text
        assert "git merge" not in text
