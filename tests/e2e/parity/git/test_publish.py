from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.publication.exception import SEPublicationBranchRefused
from hscaffold.module.board.publication.publication import BranchPublication
from tests.module.board.publication.publication.stand_in_host import StandInHost


class TestPublishParity:
    def _work(
        self, project: Path, branch: str, git: Callable[..., str], commit: Callable[[Path, str, str], None]
    ) -> None:
        git(project, "switch", "-q", "-c", branch)
        commit(project, "work.txt", f"Work of {branch}")

    def _publish(
        self,
        project: Path,
        host: StandInHost,
        console: TerminalConsole,
        title: Optional[str] = None,
        body_file: Optional[Path] = None,
    ) -> int:
        flow = BranchPublication(project, title, body_file, host=host, console=console)
        return asyncio.run(flow.publish())

    @pytest.mark.parametrize(
        ("branch", "base"),
        [("feature/harness-fix", "develop"), ("bugfix/login", "develop"), ("hotfix/1.0.1", "main")],
    )
    def test_a_branch_is_pushed_and_its_pull_request_labelled_automerge(
        self,
        branch: str,
        base: str,
        project: Path,
        remote: Path,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity row of ``TKT-28``."""
        self._work(project, branch, git, commit)
        host = StandInHost(project)

        code = self._publish(project, host, console)

        assert code == ExitCode.SUCCESS
        assert git(remote, "rev-parse", branch) == git(project, "rev-parse", "HEAD")
        assert [(head, target) for head, target, *_ in host.opened] == [(branch, base)]
        assert "automerge" in host.pulls[branch].labels

    def test_the_title_and_the_body_file_make_the_pull_request_and_a_second_run_opens_no_other(
        self,
        tmp_path: Path,
        project: Path,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity row of ``publish-branch``."""
        self._work(project, "feature/harness-fix", git, commit)
        body = tmp_path / "body.md"
        body.write_text("Why the fix.\n", encoding="utf-8")
        host = StandInHost(project)

        self._publish(project, host, console, "Fix the harness", body)
        self._publish(project, host, console, "Fix the harness", body)

        assert [(title, text) for _, _, title, text, _ in host.opened] == [("Fix the harness", "Why the fix.\n")]

    @pytest.mark.parametrize("branch", ["develop", "main", "feature/tickets", "experiment"])
    def test_a_protected_shared_or_unknown_branch_is_refused_before_any_push(
        self,
        branch: str,
        project: Path,
        remote: Path,
        console: TerminalConsole,
        git: Callable[..., str],
    ) -> None:
        """Proves the parity row of ``.claude/scripts/github/publish.py``."""
        if branch in ("develop", "main"):
            git(project, "switch", "-q", branch)
        else:
            git(project, "switch", "-q", "-c", branch)
        host = StandInHost(project)
        before = git(remote, "for-each-ref", "--format=%(refname) %(objectname)")

        with pytest.raises(SEPublicationBranchRefused):
            self._publish(project, host, console)

        assert host.calls == []
        assert git(remote, "for-each-ref", "--format=%(refname) %(objectname)") == before

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks a workflow that merges a labelled pull request once its checks pass.",
    )
    def test_the_labelled_pull_request_is_merged_by_the_pipeline(self, pipeline: str) -> None:
        """Proves the parity row of ``TKT-28``."""
        assert "gh pr merge" in pipeline
