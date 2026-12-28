from __future__ import annotations

# Standard library imports
import asyncio
import shlex
import subprocess
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.branch.listing.listing import BranchListing
from hscaffold.module.board.branch.prune.prune import BranchPrune
from hscaffold.module.rule.hook.guard.branch.branch import SyncBranchesHook
from tests.module.lifecycle.tty import TtyProbe


class TestBranchParity:
    def _sample(self, project: Path, git: Callable[..., str], commit: Callable[[Path, str, str], None]) -> Path:
        """Add a merged branch, a branch of a done ticket, a live branch and a new commit on ``develop``."""
        git(project, "switch", "-q", "-c", "feature/T1.01", "develop")
        commit(project, "first.txt", "T1.01: First attempt")
        git(project, "switch", "-q", "-c", "feature/billing", "develop")
        commit(project, "billing.txt", "Add billing")
        git(project, "switch", "-q", "develop")
        git(project, "branch", "feature/merged")
        commit(project, "done.txt", "T1.01: Finish the first ticket")
        git(project, "push", "-q", "origin", "--all")
        git(project, "fetch", "-q", "origin")
        return project

    def _branches(self, root: Path, git: Callable[..., str]) -> List[str]:
        return git(root, "branch", "--format=%(refname:short)").splitlines()

    def _prune(self, root: Path, console: TerminalConsole, dry_run: bool = False, rebase: bool = False) -> ExitCode:
        return asyncio.run(BranchPrune(root, dry_run=dry_run, rebase_live=rebase, console=console).prune())

    def test_every_branch_gets_one_verdict_against_the_development_branch(
        self,
        project: Path,
        probe: TtyProbe,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity rows of ``TKT-25`` and ``tickets-branches``."""
        root = self._sample(project, git, commit)
        before = git(root, "for-each-ref", "--format=%(refname) %(objectname)")

        code = asyncio.run(BranchListing(root, console=console).branches())

        rows = {line.split(":")[0].strip(): line for line in probe.output.getvalue().splitlines() if ":" in line}
        assert code == ExitCode.SUCCESS
        assert "keep (protected)" in rows["main"]
        assert "merged" in rows["feature/merged"]
        assert "abandoned" in rows["feature/T1.01"]
        assert "live" in rows["feature/billing"]
        assert git(root, "for-each-ref", "--format=%(refname) %(objectname)") == before

    def test_the_finished_branches_are_deleted_after_a_backup_that_restores_them(
        self,
        project: Path,
        remote: Path,
        probe: TtyProbe,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity rows of ``TKT-25`` and ``tickets-prune``."""
        root = self._sample(project, git, commit)
        tip = git(root, "rev-parse", "feature/T1.01")

        code = self._prune(root, console)

        assert code == ExitCode.SUCCESS
        for gone in ("feature/merged", "feature/T1.01"):
            assert gone not in self._branches(root, git)
            assert gone not in self._branches(remote, git)
        for kept in ("main", "develop", "feature/billing"):
            assert kept in self._branches(root, git)
            assert kept in self._branches(remote, git)
        prefix = BranchPrune.RESTORE.split("{command}")[0]
        (line,) = [text for text in probe.output.getvalue().splitlines() if text.startswith(prefix)]
        subprocess.run(shlex.split(line[len(prefix) :]), cwd=root, check=True, capture_output=True)
        assert git(root, "rev-parse", "feature/T1.01") == tip

    def test_a_dry_run_of_the_prune_changes_nothing(
        self,
        project: Path,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity row of ``tickets-prune``."""
        root = self._sample(project, git, commit)
        before = git(root, "for-each-ref", "--format=%(refname) %(objectname)")

        code = self._prune(root, console, dry_run=True)

        assert code == ExitCode.SUCCESS
        assert git(root, "for-each-ref", "--format=%(refname) %(objectname)") == before

    def test_the_live_branches_alone_are_rebased_onto_the_development_branch(
        self,
        project: Path,
        remote: Path,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity rows of ``TKT-25`` and ``tickets-sync``."""
        root = self._sample(project, git, commit)
        develop = git(root, "rev-parse", "develop")
        published = git(remote, "rev-parse", "feature/billing")

        code = self._prune(root, console, rebase=True)

        assert code == ExitCode.SUCCESS
        assert git(root, "merge-base", "develop", "feature/billing") == develop
        assert git(root, "log", "-1", "--format=%s", "feature/billing") == "Add billing"
        assert git(root, "rev-parse", "develop") == develop
        assert git(remote, "rev-parse", "feature/billing") == published
        assert git(root, "branch", "--show-current") == "develop"

    def test_the_host_rebases_the_open_pull_requests_after_each_merge(self, pipeline: str) -> None:
        """Proves the parity row of ``TKT-25``."""
        assert "github.ref == 'refs/heads/develop'" in pipeline
        assert 'gh pr update-branch "$number" --repo "$GH_REPO" --rebase' in pipeline

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks a fast-forward of the checked-out branch to the development branch.",
    )
    def test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch(
        self,
        project: Path,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity row of ``tickets-sync``."""
        git(project, "branch", "feature/tickets")
        commit(project, "newer.txt", "Newer work")
        git(project, "push", "-q", "origin", "develop")
        git(project, "switch", "-q", "feature/tickets")

        self._prune(project, console, rebase=True)

        assert git(project, "rev-parse", "HEAD") == git(project, "rev-parse", "develop")

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks a synchronisation command that the sync-branches hook starts.",
    )
    def test_a_session_start_synchronises_the_branches(
        self,
        project: Path,
        run_hook: Callable[[str, Dict[str, JsonValue]], Tuple[ExitCode, str]],
    ) -> None:
        """Proves the parity row of ``.claude/hooks/session/sync_branches.py``."""
        code, said = run_hook("sync-branches", {"cwd": str(project), "hook_event_name": "SessionStart"})

        assert code == ExitCode.SUCCESS
        assert SyncBranchesHook.NO_COMMAND_MESSAGE not in said
