from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.finish.fixup.exception import SETicketFixupConflict
from tests.module.ticket.finish.finish.helpers import BRANCH, origin_of
from tests.module.ticket.finish.fixup.commit.commit.helpers import (
    SUBJECT,
    a_finished_ticket,
    a_fixup,
    a_ticket_worktree,
    bytes_of,
    parents_of,
    push_on_develop,
    sha_of,
    state_of,
)
from tests.module.ticket.run.helpers import git, worktrees


class TestFixupCommitMerge:
    def test_a_branch_that_merges_cleanly_has_no_conflict(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        push_on_develop(root, {"README.md": "# Changed by a colleague\n"})

        assert asyncio.run(a_fixup(root).conflicts()) is False

    def test_a_line_changed_on_both_sides_is_a_conflict(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path, ticket_files={"other.py": "OTHER = 2\n"})
        push_on_develop(root, {"other.py": "OTHER = 3\n"})

        assert asyncio.run(a_fixup(root).conflicts()) is True

    def test_the_development_branch_is_merged_with_a_merge_commit(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        development = push_on_develop(root, {"README.md": "# Changed by a colleague\n"})
        tip = sha_of(root, BRANCH)
        published = sha_of(origin_of(root), BRANCH)
        before = state_of(root)

        merge = asyncio.run(a_fixup(root).merge_development())

        assert sha_of(root, BRANCH) == merge
        assert parents_of(root, merge) == [tip, development]
        assert git(root, "log", "-1", "--format=%B", merge) == f"Merge develop into {BRANCH}"
        assert bytes_of(root, merge, "README.md") == b"# Changed by a colleague\n"
        assert sha_of(origin_of(root), BRANCH) == published
        assert state_of(root) == before

    def test_a_list_file_changed_on_both_sides_is_merged_and_the_fix_up_sits_above(self, tmp_path: Path) -> None:
        root = a_finished_ticket(
            tmp_path,
            base_files={"list.txt": "alpha\nomega\n"},
            ticket_files={"list.txt": "alpha\nticket\nomega\n"},
        )
        development = push_on_develop(root, {"list.txt": "alpha\ndevelop\nomega\n"})
        tip = sha_of(root, BRANCH)
        published = sha_of(origin_of(root), BRANCH)
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        fixup = a_fixup(root, entries=[MergeableFile(pattern="list.txt", kind=MergeKind.LIST)])

        merge = asyncio.run(fixup.merge_development())
        commit = asyncio.run(fixup.commit(["src/new.py"], SUBJECT))

        assert bytes_of(root, merge, "list.txt") == b"alpha\ndevelop\nticket\nomega\n"
        assert parents_of(root, merge) == [tip, development]
        assert parents_of(root, commit) == [merge]
        assert bytes_of(root, commit, "list.txt") == b"alpha\ndevelop\nticket\nomega\n"
        assert sha_of(origin_of(root), BRANCH) == published
        git(root, "push", "-q", "origin", BRANCH)
        assert sha_of(origin_of(root), BRANCH) == commit

    def test_the_merge_in_the_tickets_own_worktree_updates_that_worktree(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path)
        checkout = a_ticket_worktree(root)
        push_on_develop(root, {"README.md": "# Changed by a colleague\n"})
        before = state_of(root)

        merge = asyncio.run(a_fixup(root, checkout).merge_development())

        assert sha_of(root, BRANCH) == merge
        assert sha_of(checkout, "HEAD") == merge
        assert (checkout / "README.md").read_bytes() == b"# Changed by a colleague\n"
        assert git(checkout, "status", "--porcelain") == ""
        assert state_of(root) == before

    def test_a_conflict_no_rule_resolves_is_refused_and_the_branch_stays(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path, ticket_files={"other.py": "OTHER = 2\n"})
        push_on_develop(root, {"other.py": "OTHER = 3\n"})
        tip = sha_of(root, BRANCH)
        before = state_of(root)
        registered = worktrees(root)
        fixup = a_fixup(root)

        with pytest.raises(SETicketFixupConflict):
            asyncio.run(fixup.merge_development())
        asyncio.run(fixup.remove())

        assert sha_of(root, BRANCH) == tip
        assert state_of(root) == before
        assert worktrees(root) == registered

    def test_a_refused_conflict_in_the_tickets_own_worktree_aborts_the_merge(self, tmp_path: Path) -> None:
        root = a_finished_ticket(tmp_path, ticket_files={"other.py": "OTHER = 2\n"})
        checkout = a_ticket_worktree(root)
        push_on_develop(root, {"other.py": "OTHER = 3\n"})
        tip = sha_of(root, BRANCH)

        with pytest.raises(SETicketFixupConflict):
            asyncio.run(a_fixup(root, checkout).merge_development())

        assert sha_of(checkout, "HEAD") == tip
        assert git(checkout, "status", "--porcelain") == ""
        assert (checkout / "other.py").read_bytes() == b"OTHER = 2\n"
