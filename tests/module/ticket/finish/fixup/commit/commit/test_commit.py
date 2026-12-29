from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import pytest

from hscaffold.core.git.exception import SEGitError
from hscaffold.module.ticket.finish.fixup.commit.commit import FixupCommit
from tests.module.ticket.finish.finish.helpers import BRANCH, committed_files, origin_of
from tests.module.ticket.finish.fixup.commit.commit.helpers import (
    MESSAGE,
    SUBJECT,
    a_finished_ticket,
    a_fixup,
    a_ticket_worktree,
    bytes_of,
    parents_of,
    sha_of,
    state_of,
)
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable
from tests.module.ticket.run.helpers import TICKET, git, worktrees


class TestFixupCommit:
    @pytest.mark.parametrize("subject", [SUBJECT, f"  {SUBJECT}  ", f"{SUBJECT}\n"])
    def test_the_message_is_the_ticket_and_the_stripped_subject(self, tmp_path: Path, subject: str) -> None:
        assert a_fixup(tmp_path).message(subject) == MESSAGE

    def test_the_temporary_worktree_is_beside_the_main_checkout(self, tmp_path: Path) -> None:
        root = tmp_path / "checkout"

        assert a_fixup(root).folder() == tmp_path / "checkout-fixup" / TICKET

    def test_only_the_paths_that_differ_from_the_branch_are_changed_in_the_order_given(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        (root / "src" / "added.py").write_text("ADDED = 1\n", encoding="utf-8")
        (root / "tests" / "test_new.py").unlink()
        paths = ["tests/test_new.py", "README.md", "src/new.py", "src/absent.py", "other.py", "src/added.py"]

        changed = asyncio.run(a_fixup(root).changed(paths))

        assert changed == ["tests/test_new.py", "src/new.py", "src/added.py"]

    def test_the_fix_up_is_one_commit_of_the_named_paths_above_the_first_commit(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        first = sha_of(root, BRANCH)
        first_parents = parents_of(root, first)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        (root / "src" / "added.py").write_text("ADDED = 1\n", encoding="utf-8")
        (root / "tests" / "test_new.py").write_text("def test_other() -> None:\n    pass\n", encoding="utf-8")

        commit = asyncio.run(a_fixup(root).commit(["src/new.py", "src/added.py"], f" {SUBJECT} "))

        assert sha_of(root, BRANCH) == commit
        assert parents_of(root, commit) == [first]
        assert parents_of(root, first) == first_parents
        assert sorted(committed_files(root, commit)) == ["src/added.py", "src/new.py"]
        assert bytes_of(root, commit, "src/new.py") == b"NEW = 2\n"
        assert git(root, "log", "-1", "--format=%B", commit) == MESSAGE

    def test_a_path_missing_in_the_checkout_is_removed_by_the_commit(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").unlink()

        commit = asyncio.run(a_fixup(root).commit(["src/new.py"], SUBJECT))

        assert "src/new.py" not in git(root, "ls-tree", "-r", "--name-only", commit).splitlines()
        assert committed_files(root, commit) == ["src/new.py"]

    def test_the_main_checkout_is_left_as_it_was(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        before = state_of(root)

        asyncio.run(a_fixup(root).commit(["src/new.py"], SUBJECT))

        assert state_of(root) == before

    def test_the_commit_is_made_in_the_tickets_own_worktree(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        checkout = a_ticket_worktree(root)
        first = sha_of(root, BRANCH)
        (checkout / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        before = state_of(root)
        fixup = a_fixup(root, checkout)

        commit = asyncio.run(fixup.commit(["src/new.py"], SUBJECT))

        assert sha_of(root, BRANCH) == commit
        assert sha_of(checkout, "HEAD") == commit
        assert git(checkout, "symbolic-ref", "HEAD") == f"refs/heads/{BRANCH}"
        assert git(checkout, "status", "--porcelain", "--", "src/new.py") == ""
        assert parents_of(root, commit) == [first]
        assert committed_files(root, commit) == ["src/new.py"]
        assert not fixup.folder().exists()
        assert state_of(root) == before

    def test_a_commit_that_is_not_pushed_is_kept(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        fixup = a_fixup(root)
        commit = asyncio.run(fixup.commit(["src/new.py"], SUBJECT))

        assert asyncio.run(fixup.kept(SUBJECT)) == commit
        assert asyncio.run(fixup.pushed(SUBJECT)) is None

    def test_a_commit_on_origin_is_pushed_and_no_longer_kept(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        fixup = a_fixup(root)
        commit = asyncio.run(fixup.commit(["src/new.py"], SUBJECT))
        git(root, "push", "-q", "origin", BRANCH)

        assert asyncio.run(fixup.pushed(SUBJECT)) == commit
        assert asyncio.run(fixup.kept(SUBJECT)) is None

    def test_a_commit_already_on_the_development_branch_is_not_pushed(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        fixup = a_fixup(root)
        asyncio.run(fixup.commit(["src/new.py"], SUBJECT))
        git(root, "push", "-q", "origin", BRANCH, f"{BRANCH}:develop")
        git(root, "fetch", "-q", "origin")

        assert asyncio.run(fixup.pushed(SUBJECT)) is None

    def test_no_commit_of_another_subject_is_found(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        fixup = a_fixup(root)

        assert asyncio.run(fixup.kept(SUBJECT)) is None
        assert asyncio.run(fixup.pushed(SUBJECT)) is None

    def test_identical_samples_give_the_same_commit_content_whatever_autocrlf_says(self, tmp_path: Path) -> None:
        (tmp_path / "one").mkdir()
        root = a_finished_ticket(tmp_path / "one")
        shutil.copytree(tmp_path / "one", tmp_path / "two")
        twin = tmp_path / "two" / root.name
        git(twin, "remote", "set-url", "origin", str(origin_of(twin)))
        git(twin, "config", "core.autocrlf", "true")
        described = []
        for sample in (root, twin):
            (sample / "src" / "new.py").write_bytes(b"NEW = 2\r\nOTHER = 3\r\n")
            commit = asyncio.run(a_fixup(sample).commit(["src/new.py"], SUBJECT))
            assert bytes_of(sample, commit, "src/new.py") == b"NEW = 2\r\nOTHER = 3\r\n"
            described.append(git(sample, "show", "-s", "--format=%T%n%B", commit))
            described.append(git(sample, "show", "-s", "--format=%T", f"{commit}^"))

        assert described[0:2] == described[2:4]

    def test_a_branch_that_does_not_exist_cannot_receive_a_commit(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        fixup = FixupCommit(root, root, TICKET, "feature/T9.99", "develop", StandInMergeable([]))

        with pytest.raises(SEGitError):
            asyncio.run(fixup.commit(["src/new.py"], SUBJECT))

    def test_removing_leaves_no_temporary_worktree_registered(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        before = worktrees(root)
        fixup = a_fixup(root)
        fixup.folder().parent.mkdir(parents=True)
        git(root, "worktree", "add", "-q", "--detach", str(fixup.folder()), BRANCH)

        asyncio.run(fixup.remove())

        assert worktrees(root) == before
        assert not fixup.folder().exists()

    def test_removing_when_nothing_is_left_does_nothing(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        before = worktrees(root)
        fixup = a_fixup(root)

        asyncio.run(fixup.remove())
        asyncio.run(fixup.remove())

        assert worktrees(root) == before
