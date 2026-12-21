from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.module.ticket.group.checkout.checkout import TicketCheckout
from hscaffold.module.ticket.group.exception import SETicketGroupCheckoutFailed
from tests.module.ticket.run.helpers import git, worktrees

TICKET = "T9.01"


def a_project(tmp_path: Path) -> Path:
    """Create a real repository on ``develop`` with one commit and an untracked ticket folder."""
    root = tmp_path / "project"
    root.mkdir()
    git(root, "init", "-q", "-b", "develop")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    (root / "README.md").write_text("first\n", encoding="utf-8")
    git(root, "add", "README.md")
    git(root, "commit", "-q", "-m", "first")
    (root / "docs" / "tickets" / TICKET).mkdir(parents=True)
    (root / "docs" / "tickets" / TICKET / "TICKET.md").write_text("# ticket\n", encoding="utf-8")
    (root / "harness.yaml").write_text("project:\n  name: demo\n", encoding="utf-8")
    return root


class TestTicketCheckout:
    def test_the_path_is_beside_the_checkout_in_a_folder_of_its_own(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        checkout = TicketCheckout(root, TICKET, "develop")
        assert checkout.path() == root.resolve().parent / "project-tickets" / TICKET

    def test_the_branch_is_named_after_the_ticket(self, tmp_path: Path) -> None:
        assert TicketCheckout(a_project(tmp_path), TICKET, "develop").branch() == f"feature/{TICKET}"

    def test_create_adds_a_worktree_on_the_ticket_branch(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        checkout = TicketCheckout(root, TICKET, "develop")
        path = asyncio.run(checkout.create())
        assert path == checkout.path()
        assert f"worktree {path}" in worktrees(root)
        assert git(path, "rev-parse", "--abbrev-ref", "HEAD") == f"feature/{TICKET}"
        assert git(path, "rev-parse", "HEAD") == git(root, "rev-parse", "develop")

    def test_create_starts_from_the_remote_development_branch_when_there_is_one(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        git(tmp_path, "init", "-q", "--bare", "origin.git")
        git(root, "remote", "add", "origin", str(tmp_path / "origin.git"))
        git(root, "push", "-q", "origin", "develop")
        pushed = git(root, "rev-parse", "origin/develop")
        (root / "README.md").write_text("second\n", encoding="utf-8")
        git(root, "commit", "-q", "-am", "second")
        path = asyncio.run(TicketCheckout(root, TICKET, "develop").create())
        assert git(path, "rev-parse", "HEAD") == pushed
        assert git(root, "rev-parse", "develop") != pushed

    def test_create_copies_the_untracked_ticket_folder_and_the_configuration(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        path = asyncio.run(TicketCheckout(root, TICKET, "develop").create())
        assert (path / "docs" / "tickets" / TICKET / "TICKET.md").read_text(encoding="utf-8") == "# ticket\n"
        assert (path / "harness.yaml").read_text(encoding="utf-8") == "project:\n  name: demo\n"

    def test_a_second_create_changes_nothing_and_returns_the_same_path(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        checkout = TicketCheckout(root, TICKET, "develop")
        first = asyncio.run(checkout.create())
        listed = worktrees(root)
        head = git(first, "rev-parse", "HEAD")
        second = asyncio.run(checkout.create())
        assert second == first
        assert worktrees(root) == listed
        assert git(second, "rev-parse", "HEAD") == head

    def test_an_existing_branch_is_reused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        git(root, "branch", f"feature/{TICKET}")
        path = asyncio.run(TicketCheckout(root, TICKET, "develop").create())
        assert git(path, "rev-parse", "--abbrev-ref", "HEAD") == f"feature/{TICKET}"
        assert f"worktree {path}" in worktrees(root)

    def test_the_main_checkout_is_left_as_it_was(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        head = git(root, "rev-parse", "HEAD")
        branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        index = git(root, "ls-files", "--stage")
        status = git(root, "status", "--porcelain")
        asyncio.run(TicketCheckout(root, TICKET, "develop").create())
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "rev-parse", "--abbrev-ref", "HEAD") == branch
        assert git(root, "ls-files", "--stage") == index
        assert git(root, "status", "--porcelain") == status

    def test_a_git_failure_is_reported_as_a_checkout_failure(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        with pytest.raises(SETicketGroupCheckoutFailed):
            asyncio.run(TicketCheckout(root, TICKET, "no-such-branch").create())
