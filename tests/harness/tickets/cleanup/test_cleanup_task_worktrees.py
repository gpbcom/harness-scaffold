from __future__ import annotations

# Standard library imports
import json
import os
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.cleanup.task_worktrees import TaskWorktrees
from tests.harness.tickets.helpers import git, make_repo


class TestCleanupTaskWorktrees:
    TICKET: ClassVar[str] = "T9.10"
    OTHER: ClassVar[str] = "T9.11"

    @pytest.fixture
    def main(self, tmp_path: Path) -> Path:
        return make_repo(tmp_path)

    @pytest.fixture
    def worktrees(self) -> TaskWorktrees:
        return TaskWorktrees()

    def a_worktree(self, main: Path, number: int, ticket: Optional[str], mtime: int) -> Path:
        """Add a worker worktree with its branch, and its ticket marker dated ``mtime``."""
        path = main.parent / f"worker-{number}"
        git(main, "worktree", "add", "-b", f"worktree-wf_0a1b2c-3d4-{number}", str(path))
        if ticket is not None:
            marker = Path(git(path, "rev-parse", "--absolute-git-dir")) / "erp-ticket"
            marker.write_text(ticket + "\n", encoding="utf-8")
            os.utime(marker, (mtime, mtime))
        return path

    def a_state(self, main: Path, ticket: str, integrated: List[str]) -> None:
        folder = main / ".git" / "erp" / ticket
        folder.mkdir(parents=True, exist_ok=True)
        content = {"ticket": ticket, "integrated": integrated, "tree": ""}
        (folder / "state.json").write_text(json.dumps(content), encoding="utf-8")

    def a_record(
        self, main: Path, ticket: str, folder: str, task: str, worktree: Path, number: int, text: Optional[str] = None
    ) -> None:
        """Write a hand-off record of ``task`` for the worktree ``number``."""
        target = main / ".git" / "erp" / ticket / folder
        target.mkdir(parents=True, exist_ok=True)
        content = {"task": task, "worktree": str(worktree), "branch": f"worktree-wf_0a1b2c-3d4-{number}"}
        (target / f"{task}-{number}.json").write_text(text or json.dumps(content), encoding="utf-8")

    def a_verdict(
        self,
        number: int,
        path: Optional[Path],
        kind: BranchKind = BranchKind.MERGED,
        name: Optional[str] = None,
        remote: bool = False,
        folder: Optional[Path] = None,
    ) -> BranchVerdict:
        return BranchVerdict(
            name or f"worktree-wf_0a1b2c-3d4-{number}",
            kind,
            "merged into develop",
            remote=remote,
            worktree=path,
            folder=folder,
        )

    def test_ticket_of_reads_the_marker(self, main: Path, worktrees: TaskWorktrees) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)

        assert worktrees.ticket_of(path) == self.TICKET

    def test_ticket_of_is_none_without_a_marker(self, main: Path, worktrees: TaskWorktrees) -> None:
        path = self.a_worktree(main, 1, None, 100)

        assert worktrees.ticket_of(path) is None

    def test_ticket_of_is_none_for_a_value_that_is_no_ticket_id(self, main: Path, worktrees: TaskWorktrees) -> None:
        path = self.a_worktree(main, 1, "not-a-ticket", 100)

        assert worktrees.ticket_of(path) is None

    @pytest.mark.parametrize("folder", ["pending", "applied", "refused"])
    def test_task_of_finds_a_record_naming_the_worktree(
        self, main: Path, worktrees: TaskWorktrees, folder: str
    ) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_record(main, self.TICKET, folder, "K03", path, 1)

        assert worktrees.task_of(main, self.TICKET, path, "worktree-other") == "K03"

    @pytest.mark.parametrize("folder", ["pending", "applied", "refused"])
    def test_task_of_finds_a_record_naming_the_branch(self, main: Path, worktrees: TaskWorktrees, folder: str) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_record(main, self.TICKET, folder, "K04", main.parent / "gone", 1)

        assert worktrees.task_of(main, self.TICKET, path, "worktree-wf_0a1b2c-3d4-1") == "K04"

    def test_task_of_is_none_when_no_record_names_the_worktree(self, main: Path, worktrees: TaskWorktrees) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_record(main, self.TICKET, "pending", "K03", main.parent / "gone", 2)

        assert worktrees.task_of(main, self.TICKET, path, "worktree-wf_0a1b2c-3d4-1") is None

    def test_task_of_skips_an_unreadable_record(self, main: Path, worktrees: TaskWorktrees) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_record(main, self.TICKET, "pending", "K01", path, 9, text="{not json")
        self.a_record(main, self.TICKET, "applied", "K03", path, 1)

        assert worktrees.task_of(main, self.TICKET, path, "worktree-x") == "K03"

    def test_only_the_newer_of_two_worktrees_of_a_task_is_kept(self, main: Path, worktrees: TaskWorktrees) -> None:
        older = self.a_worktree(main, 1, self.TICKET, 100)
        newer = self.a_worktree(main, 2, self.TICKET, 200)
        self.a_state(main, self.TICKET, [])
        self.a_record(main, self.TICKET, "pending", "K03", older, 1)
        self.a_record(main, self.TICKET, "pending", "K03", newer, 2)

        result = worktrees.keep(main, [self.a_verdict(1, older), self.a_verdict(2, newer)], {self.TICKET})

        assert result[0].kind == BranchKind.MERGED
        assert result[1].kind == BranchKind.OPEN
        assert result[1].reason.startswith(TaskWorktrees.KEPT_PREFIX)
        assert self.TICKET in result[1].reason
        assert "K03" in result[1].reason
        assert result[1].own_kind == BranchKind.MERGED
        assert result[1].worktree == newer

    def test_a_worktree_of_an_integrated_task_stays_deletable(self, main: Path, worktrees: TaskWorktrees) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_state(main, self.TICKET, ["K03"])
        self.a_record(main, self.TICKET, "applied", "K03", path, 1)
        verdicts = [self.a_verdict(1, path)]

        assert worktrees.keep(main, verdicts, {self.TICKET}) == verdicts

    def test_a_worktree_of_a_task_changed_since_its_integration_is_kept(
        self, main: Path, worktrees: TaskWorktrees
    ) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_state(main, self.TICKET, ["K03"])
        self.a_record(main, self.TICKET, "applied", "K03", path, 1)
        state_file = main / ".git" / "erp" / self.TICKET / "state.json"
        state = json.loads(state_file.read_text(encoding="utf-8"))
        state_file.write_text(json.dumps({**state, "definitions": {"K03": "as integrated"}}), encoding="utf-8")
        plan = main / "docs" / "tickets" / self.TICKET / "PLAN.md"
        plan.parent.mkdir(parents=True, exist_ok=True)
        keys = ("title", "agent", "depends_on", "files", "brief", "done_when", "wave")
        task = {"id": "K03", **{key: "" for key in keys}}
        plan.write_text(f"```json\n{json.dumps([task])}\n```\n", encoding="utf-8")

        result = worktrees.keep(main, [self.a_verdict(1, path)], {self.TICKET})

        assert result[0].kind == BranchKind.OPEN
        assert "K03" in result[0].reason

    def test_a_worktree_whose_task_no_record_names_is_kept_as_task_unknown(
        self, main: Path, worktrees: TaskWorktrees
    ) -> None:
        path = self.a_worktree(main, 1, self.TICKET, 100)
        self.a_state(main, self.TICKET, [])

        result = worktrees.keep(main, [self.a_verdict(1, path)], {self.TICKET})

        assert result[0].kind == BranchKind.OPEN
        assert "task unknown" in result[0].reason

    def test_other_verdicts_are_unchanged(self, main: Path, worktrees: TaskWorktrees) -> None:
        closed = self.a_worktree(main, 1, self.OTHER, 100)
        unmarked = self.a_worktree(main, 2, None, 100)
        self.a_state(main, self.TICKET, [])
        verdicts = [
            self.a_verdict(1, closed),
            self.a_verdict(2, unmarked),
            self.a_verdict(3, unmarked, remote=True),
            self.a_verdict(4, None, name="leftover", folder=main.parent / "leftover"),
            self.a_verdict(5, closed, name="feature/other"),
        ]

        assert worktrees.keep(main, verdicts, {self.TICKET}) == verdicts

    def test_a_newest_worktree_already_open_keeps_its_verdict(self, main: Path, worktrees: TaskWorktrees) -> None:
        older = self.a_worktree(main, 1, self.TICKET, 100)
        newer = self.a_worktree(main, 2, self.TICKET, 200)
        self.a_state(main, self.TICKET, [])
        self.a_record(main, self.TICKET, "pending", "K03", older, 1)
        self.a_record(main, self.TICKET, "pending", "K03", newer, 2)
        verdicts = [self.a_verdict(1, older), self.a_verdict(2, newer, kind=BranchKind.OPEN)]

        assert worktrees.keep(main, verdicts, {self.TICKET}) == verdicts

    def test_the_list_keeps_its_length_and_order(self, main: Path, worktrees: TaskWorktrees) -> None:
        first = self.a_worktree(main, 1, self.TICKET, 100)
        second = self.a_worktree(main, 2, self.TICKET, 200)
        self.a_state(main, self.TICKET, [])
        self.a_record(main, self.TICKET, "pending", "K03", first, 1)
        self.a_record(main, self.TICKET, "pending", "K03", second, 2)
        verdicts = [self.a_verdict(2, second), self.a_verdict(1, first)]

        result = worktrees.keep(main, verdicts, {self.TICKET})

        assert [verdict.name for verdict in result] == [verdict.name for verdict in verdicts]

    def test_kept_returns_only_the_verdicts_kept_in_order(self, main: Path, worktrees: TaskWorktrees) -> None:
        older = self.a_worktree(main, 1, self.TICKET, 100)
        newer = self.a_worktree(main, 2, self.TICKET, 200)
        self.a_state(main, self.TICKET, [])
        self.a_record(main, self.TICKET, "pending", "K03", older, 1)
        self.a_record(main, self.TICKET, "pending", "K03", newer, 2)

        result = worktrees.keep(main, [self.a_verdict(1, older), self.a_verdict(2, newer)], {self.TICKET})

        assert worktrees.kept(result) == [result[1]]

    def test_keep_run_twice_gives_the_same_result(self, main: Path, worktrees: TaskWorktrees) -> None:
        older = self.a_worktree(main, 1, self.TICKET, 100)
        newer = self.a_worktree(main, 2, self.TICKET, 200)
        self.a_state(main, self.TICKET, [])
        self.a_record(main, self.TICKET, "pending", "K03", older, 1)
        self.a_record(main, self.TICKET, "pending", "K03", newer, 2)

        once = worktrees.keep(main, [self.a_verdict(1, older), self.a_verdict(2, newer)], {self.TICKET})

        assert worktrees.keep(main, once, {self.TICKET}) == once
