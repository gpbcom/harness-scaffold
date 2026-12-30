from __future__ import annotations

# Standard library imports
import asyncio
import logging
import shutil
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.ticket.start.rule.checkout.checkout import StartCheckout
from tests.module.ticket.run.helpers import git
from tests.module.ticket.start.rule.rule.helpers import OTHER, THIRD, TICKET, a_repository, commit, merge


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not on the PATH")
class TestStartCheckout:
    def test_a_merged_prerequisite_that_head_holds_is_not_missing(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        checkout = StartCheckout(root, "develop")

        assert asyncio.run(checkout.merge_commit(TICKET)) == git(root, "rev-parse", "HEAD")
        assert asyncio.run(checkout.missing([TICKET], root)) == []

    def test_a_checkout_behind_the_origin_development_branch_lacks_the_prerequisite(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        merged = git(root, "rev-parse", "HEAD")
        git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        git(root, "reset", "-q", "--soft", "HEAD~1")
        checkout = StartCheckout(root, "develop")

        assert asyncio.run(checkout.merge_commit(TICKET)) == merged
        assert asyncio.run(checkout.missing([TICKET], root)) == [TICKET]

    def test_the_missing_prerequisites_are_sorted(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        merge(root, OTHER)
        git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        git(root, "reset", "-q", "--soft", "HEAD~2")
        checkout = StartCheckout(root, "develop")

        assert asyncio.run(checkout.missing([OTHER, THIRD, TICKET], root)) == [TICKET, OTHER]

    def test_a_worktree_made_from_the_origin_development_branch_holds_the_prerequisite(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        git(root, "reset", "-q", "--soft", "HEAD~1")
        worktree = tmp_path / "worktree"
        git(root, "worktree", "add", "-q", "--detach", str(worktree), "origin/develop")
        checkout = StartCheckout(root, "develop")

        assert asyncio.run(checkout.missing([TICKET], worktree)) == []

    def test_the_newest_commit_naming_the_ticket_is_its_merge_commit(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        commit(root, f"{TICKET} follow-up")
        newest = git(root, "rev-parse", "HEAD")
        commit(root, f"Mention {TICKET} later in the subject")

        assert asyncio.run(StartCheckout(root, "develop").merge_commit(TICKET)) == newest

    def test_a_prerequisite_with_no_merge_commit_is_never_missing(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")
        git(root, "checkout", "-q", "-b", "feature/unmerged")
        commit(root, f"{TICKET}: work not merged")
        git(root, "checkout", "-q", "develop")
        checkout = StartCheckout(root, "develop")

        assert asyncio.run(checkout.merge_commit(TICKET)) is None
        assert asyncio.run(checkout.missing([TICKET, OTHER], root)) == []

    def test_no_prerequisite_gives_an_empty_list(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "checkout")

        assert asyncio.run(StartCheckout(root, "develop").missing([], root)) == []

    def test_a_folder_that_is_no_git_checkout_gives_an_empty_list_and_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        plain = tmp_path / "plain"
        plain.mkdir()

        with caplog.at_level(logging.WARNING):
            missing = asyncio.run(StartCheckout(root, "develop").missing([TICKET], plain))

        assert missing == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_failing_git_gives_no_merge_commit_and_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = a_repository(tmp_path / "checkout")
        merge(root, TICKET)
        process = GitProcess(executable=str(tmp_path / "no-git"))
        checkout = StartCheckout(root, "develop", git=process)

        with caplog.at_level(logging.WARNING):
            found = asyncio.run(checkout.merge_commit(TICKET))

        assert found is None
        assert asyncio.run(checkout.missing([TICKET], root)) == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)
