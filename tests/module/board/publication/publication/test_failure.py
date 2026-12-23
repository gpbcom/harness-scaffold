from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Callable, ClassVar, List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.publication.exception import (
    SEPublicationAutomergeRefused,
    SEPublicationCredentialMissing,
    SEPublicationPullRequestRefused,
    SEPublicationPushFailed,
)
from hscaffold.module.board.publication.publication import BranchPublication
from tests.module.board.publication.publication.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe


class TestPublicationFailures:
    BRANCH: ClassVar[str] = "feature/own-work"

    def _publish(self, root: Path, probe: TtyProbe, host: GitHostAdapter) -> int:
        flow = BranchPublication(root, host=host, console=TerminalConsole(probe=probe))
        return asyncio.run(flow.publish())

    def test_a_refused_push_quotes_git_and_makes_no_pull_request_call(
        self,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, push_refused=True)

        with pytest.raises(SEPublicationPushFailed) as error:
            self._publish(project, probe, host)

        assert StandInHost.PUSH_MESSAGE in error.value.cause
        assert error.value.exit_code == ExitCode.FAILURE
        assert host.calls == ["push_branch"]
        assert self.BRANCH not in remote_branches()

    @pytest.mark.parametrize(("credential_missing", "unauthorized"), [(True, False), (False, True)])
    def test_a_missing_or_refused_credential_says_the_branch_is_pushed_and_shows_no_secret(
        self,
        credential_missing: bool,
        unauthorized: bool,
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        caplog: pytest.LogCaptureFixture,
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        caplog.set_level(logging.DEBUG)
        on_branch(self.BRANCH)
        host = StandInHost(project, credential_missing=credential_missing, unauthorized=unauthorized)

        with pytest.raises(SEPublicationCredentialMissing) as error:
            self._publish(project, probe, host)

        assert self.BRANCH in remote_branches()
        assert self.BRANCH in error.value.cause
        assert "pushed" in error.value.cause
        assert f"hscaffold credentials set {GitHubAdapter.ID}" in error.value.action
        assert StandInHost.SECRET not in str(error.value)
        assert StandInHost.SECRET not in caplog.text
        assert StandInHost.SECRET not in words()
        assert "open_pull_request" not in host.calls

    def test_a_refused_pull_request_keeps_the_branch_pushed_and_quotes_the_reason_of_the_host(
        self,
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
        remote_branches: Callable[[], List[str]],
    ) -> None:
        on_branch(self.BRANCH)
        reason = f"No commits between develop and {self.BRANCH}."
        host = StandInHost(project, open_refusal=reason)

        with pytest.raises(SEPublicationPullRequestRefused) as error:
            self._publish(project, probe, host)

        assert reason in error.value.cause
        assert "pushed" in error.value.cause
        assert self.BRANCH in remote_branches()
        assert "label_pull_request" not in host.calls

    @pytest.mark.parametrize("adapter", [GitHubAdapter, GitLabAdapter])
    def test_a_refused_label_says_the_pull_request_exists_but_will_not_merge_by_itself(
        self,
        adapter: Type[GitHostAdapter],
        project: Path,
        probe: TtyProbe,
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, adapter, label_refused=True)

        with pytest.raises(SEPublicationAutomergeRefused) as error:
            self._publish(project, probe, host)

        address = StandInHost.ADDRESS.format(number=1)
        assert f"The pull request {address} exists but will not merge by itself." in error.value.cause
        assert "enable_automerge" not in host.calls

    def test_a_label_the_host_cannot_set_is_a_warning_and_the_run_succeeds(
        self,
        project: Path,
        probe: TtyProbe,
        words: Callable[[], str],
        on_branch: Callable[[str], None],
    ) -> None:
        on_branch(self.BRANCH)
        host = StandInHost(project, label_degrades=True)

        code = self._publish(project, probe, host)

        assert code == ExitCode.SUCCESS
        text = words()
        assert StandInHost.LABEL_DEGRADATION in text
        assert f"Pull request: {StandInHost.ADDRESS.format(number=1)}" in text
