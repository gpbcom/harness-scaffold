from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import ClassVar, List, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostRefusedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.link.reading.reading import LinkReading
from hscaffold.module.board.view.link.link import TicketLinkReader
from tests.module.board.view.link.stand_in_host import StandInHost


class TestTicketLinkReader:
    BRANCH: ClassVar[str] = "feature/T6.03"
    OTHER_BRANCH: ClassVar[str] = "feature/T6.04"
    LAST_BRANCH: ClassVar[str] = "feature/T6.05"

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        root.mkdir()
        self._git(root, "init", "-q", "--initial-branch=develop")
        self._git(root, "config", "user.name", "Sample Author")
        self._git(root, "config", "user.email", "sample@example.com")
        self._git(root, "config", "commit.gpgsign", "false")
        (root / "README.md").write_text("# Sample\n", encoding="utf-8")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", "Initial commit")
        return root.resolve()

    def _git(self, folder: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True)

    def _branches(self, root: Path, *names: str) -> None:
        for name in names:
            self._git(root, "branch", name)

    def _read(
        self, root: Path, host: Optional[GitHostAdapter], tickets: List[str], plain_git: bool = False
    ) -> LinkReading:
        return asyncio.run(TicketLinkReader(root, host, plain_git).links(tickets))

    def _ids(self, reading: LinkReading) -> List[str]:
        return [entry.roadmap_id for entry in reading.entries]

    def _pull(self, number: int, branch: str) -> PullRequest:
        return PullRequest(
            number=number, address=f"https://stand-in.example/pull/{number}", head=branch, base="develop"
        )

    def _off(self, operation: str) -> Degradation:
        return Degradation(operation=operation, reason="The host does not do it.", instead="Look on the host.")

    def test_the_unreachable_line_names_the_adapter(self) -> None:
        line = TicketLinkReader.UNREACHABLE_LINE.format(adapter="github")

        assert line == "The Git host github could not be read: the pull request cells are unknown."

    def test_a_found_pull_request_has_its_failed_checks_counted(self, root: Path) -> None:
        self._branches(root, self.BRANCH)
        checks = [
            CheckRun(name="lint", state=CheckState.FAILURE),
            CheckRun(name="tests", state=CheckState.FAILURE),
            CheckRun(name="types", state=CheckState.SUCCESS),
            CheckRun(name="build", state=CheckState.PENDING),
        ]
        host = StandInHost(pulls={self.BRANCH: self._pull(12, self.BRANCH)}, checks={self.BRANCH: checks})

        reading = self._read(root, host, ["T6.03"])

        assert self._ids(reading) == ["T6.03"]
        assert reading.link_of("T6.03") == BoardLink(
            branch=self.BRANCH, pull_request=12, cell=PullRequestCell.FOUND, checks_failed=2
        )
        assert reading.warnings == []
        assert host.calls == [("find_pull_request", self.BRANCH), ("check_status", self.BRANCH)]

    def test_checks_the_host_cannot_read_count_as_no_failure(self, root: Path) -> None:
        self._branches(root, self.BRANCH)
        host = StandInHost(
            pulls={self.BRANCH: self._pull(12, self.BRANCH)}, checks={self.BRANCH: self._off("check_status")}
        )

        reading = self._read(root, host, ["T6.03"])

        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, pull_request=12, cell=PullRequestCell.FOUND)
        assert reading.warnings == []

    def test_a_branch_with_no_pull_request_has_the_cell_none(self, root: Path) -> None:
        self._branches(root, self.BRANCH)
        host = StandInHost()

        reading = self._read(root, host, ["T6.03"])

        assert self._ids(reading) == ["T6.03"]
        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH)
        assert reading.link_of("T6.03").cell == PullRequestCell.NONE
        assert reading.warnings == []
        assert host.calls == [("find_pull_request", self.BRANCH)]

    def test_a_degradation_gives_the_cell_unknown(self, root: Path) -> None:
        self._branches(root, self.BRANCH, self.OTHER_BRANCH)
        host = StandInHost(
            pulls={
                self.BRANCH: self._off("find_pull_request"),
                self.OTHER_BRANCH: self._pull(13, self.OTHER_BRANCH),
            }
        )

        reading = self._read(root, host, ["T6.03", "T6.04"])

        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, cell=PullRequestCell.UNKNOWN)
        assert reading.link_of("T6.04").cell == PullRequestCell.FOUND
        assert reading.warnings == []

    @pytest.mark.parametrize("failure", [SEGitHostUnreachableError, SEGitHostRefusedError])
    def test_a_host_that_cannot_be_read_gives_unknown_cells_and_one_warning(
        self, root: Path, failure: Type[SEGitHostError], caplog: pytest.LogCaptureFixture
    ) -> None:
        self._branches(root, self.BRANCH, self.OTHER_BRANCH, self.LAST_BRANCH)
        error = failure(StandInHost.ID, "find_pull_request", "The host failed.", "Try again.")
        host = StandInHost(errors={self.BRANCH: error})

        with caplog.at_level(logging.WARNING, logger="hscaffold"):
            reading = self._read(root, host, ["T6.03", "T6.04", "T6.05"])

        assert self._ids(reading) == ["T6.03", "T6.04", "T6.05"]
        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, cell=PullRequestCell.UNKNOWN)
        assert reading.link_of("T6.04") == BoardLink(branch=self.OTHER_BRANCH, cell=PullRequestCell.UNKNOWN)
        assert reading.link_of("T6.05") == BoardLink(branch=self.LAST_BRANCH, cell=PullRequestCell.UNKNOWN)
        line = TicketLinkReader.UNREACHABLE_LINE.format(adapter=StandInHost.ID)
        assert reading.warnings == [line]
        assert host.calls == [("find_pull_request", self.BRANCH)]
        logged = [record for record in caplog.records if record.getMessage() == line]
        assert [record.levelno for record in logged] == [logging.WARNING]

    def test_the_cells_read_before_the_host_fails_are_kept(self, root: Path) -> None:
        self._branches(root, self.BRANCH, self.OTHER_BRANCH, self.LAST_BRANCH)
        error = SEGitHostUnreachableError(StandInHost.ID, "find_pull_request", "No network.", "Try again.")
        host = StandInHost(pulls={self.BRANCH: self._pull(12, self.BRANCH)}, errors={self.OTHER_BRANCH: error})

        reading = self._read(root, host, ["T6.03", "T6.04", "T6.05"])

        assert reading.link_of("T6.03").cell == PullRequestCell.FOUND
        assert reading.link_of("T6.04").cell == PullRequestCell.UNKNOWN
        assert reading.link_of("T6.05").cell == PullRequestCell.UNKNOWN
        assert reading.warnings == [TicketLinkReader.UNREACHABLE_LINE.format(adapter=StandInHost.ID)]
        assert ("find_pull_request", self.LAST_BRANCH) not in host.calls

    def test_checks_that_cannot_be_reached_give_the_cell_unknown(self, root: Path) -> None:
        self._branches(root, self.BRANCH)
        error = SEGitHostUnreachableError(StandInHost.ID, "check_status", "No network.", "Try again.")
        host = StandInHost(pulls={self.BRANCH: self._pull(12, "head-ref")}, errors={"head-ref": error})

        reading = self._read(root, host, ["T6.03"])

        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, cell=PullRequestCell.UNKNOWN)
        assert reading.warnings == [TicketLinkReader.UNREACHABLE_LINE.format(adapter=StandInHost.ID)]

    @pytest.mark.parametrize("with_host", [True, False])
    def test_plain_git_gives_the_branch_and_never_calls_the_host(self, root: Path, with_host: bool) -> None:
        self._branches(root, self.BRANCH)
        host = StandInHost(pulls={self.BRANCH: self._pull(12, self.BRANCH)})

        reading = self._read(root, host if with_host else None, ["T6.03", "T6.04"], plain_git=True)

        assert self._ids(reading) == ["T6.03", "T6.04"]
        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, cell=PullRequestCell.PLAIN_GIT)
        assert reading.link_of("T6.04") == BoardLink()
        assert reading.warnings == []
        assert host.calls == []

    def test_with_no_host_the_branch_and_the_worktree_are_still_read(self, root: Path) -> None:
        self._branches(root, self.BRANCH)
        self._git(root, "worktree", "add", "-q", str(root / ".worktree" / "T6.03"), self.BRANCH)

        reading = self._read(root, None, ["T6.03"])

        assert self._ids(reading) == ["T6.03"]
        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, worktree=".worktree/T6.03")
        assert reading.warnings == []

    def test_the_links_follow_the_order_of_the_tickets_given(self, root: Path) -> None:
        self._branches(root, self.BRANCH, self.OTHER_BRANCH)

        reading = self._read(root, None, ["T6.05", "T6.04", "T6.03"])

        assert self._ids(reading) == ["T6.05", "T6.04", "T6.03"]

    def test_a_ticket_with_no_branch_has_an_empty_link(self, root: Path) -> None:
        self._branches(root, self.OTHER_BRANCH)
        host = StandInHost()

        reading = self._read(root, host, ["T6.03"])

        assert self._ids(reading) == ["T6.03"]
        assert reading.link_of("T6.03") == BoardLink()
        assert reading.warnings == []
        assert host.calls == []

    @pytest.mark.parametrize(
        ("folder", "expected"),
        [("project/.worktree/T6.03", ".worktree/T6.03"), ("linked/T6.03", "../linked/T6.03")],
    )
    def test_the_worktree_is_relative_to_the_root(self, root: Path, tmp_path: Path, folder: str, expected: str) -> None:
        self._branches(root, self.BRANCH)
        self._git(root, "worktree", "add", "-q", str(tmp_path / folder), self.BRANCH)

        reading = self._read(root, StandInHost(), ["T6.03"])

        assert reading.link_of("T6.03").worktree == expected
        assert reading.link_of("T6.03").branch == self.BRANCH

    def test_a_detached_worktree_belongs_to_no_ticket(self, root: Path, tmp_path: Path) -> None:
        self._branches(root, self.BRANCH)
        self._git(root, "worktree", "add", "-q", "--detach", str(tmp_path / "detached"), self.BRANCH)

        reading = self._read(root, None, ["T6.03"])

        assert self._ids(reading) == ["T6.03"]
        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH)

    def test_the_main_checkout_is_never_the_worktree_of_a_ticket(self, root: Path) -> None:
        self._git(root, "checkout", "-q", "-b", self.BRANCH)

        reading = self._read(root, None, ["T6.03"])

        assert self._ids(reading) == ["T6.03"]
        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH)

    def test_the_first_branch_of_a_ticket_is_read(self, root: Path) -> None:
        self._branches(root, self.BRANCH, "bugfix/T6.03-board")

        reading = self._read(root, None, ["T6.03"])

        assert reading.link_of("T6.03").branch == "bugfix/T6.03-board"

    def test_a_branch_with_a_worktree_is_preferred(self, root: Path, tmp_path: Path) -> None:
        self._branches(root, self.BRANCH, "bugfix/T6.03-board")
        self._git(root, "worktree", "add", "-q", str(tmp_path / "linked"), self.BRANCH)

        reading = self._read(root, None, ["T6.03"])

        assert reading.link_of("T6.03") == BoardLink(branch=self.BRANCH, worktree="../linked")

    def test_a_folder_with_no_git_repository_gives_empty_links(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = StandInHost()

        with caplog.at_level(logging.WARNING, logger="hscaffold"):
            reading = self._read(tmp_path, host, ["T6.03", "T6.04"])

        assert self._ids(reading) == ["T6.03", "T6.04"]
        assert reading.link_of("T6.03") == BoardLink()
        assert reading.link_of("T6.04") == BoardLink()
        assert reading.warnings == []
        assert host.calls == []
        assert logging.WARNING in [record.levelno for record in caplog.records]

    def test_reading_the_links_writes_nothing(self, root: Path, tmp_path: Path) -> None:
        self._branches(root, self.BRANCH)
        self._git(root, "worktree", "add", "-q", str(tmp_path / "linked"), self.BRANCH)
        before = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}

        self._read(root, StandInHost(pulls={self.BRANCH: self._pull(12, self.BRANCH)}), ["T6.03"])

        assert {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()} == before
