from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.module.ticket.start.rule.team.change.change import PullRequestChanges
from tests.extension.adapter.git.helpers import Pair, git


class TestPullRequestChanges:
    @staticmethod
    def a_repository(folder: Path) -> Path:
        folder.mkdir()
        git(folder, "init", "-q", "--initial-branch=develop")
        for key, value in (
            ("user.name", "Sample Author"),
            ("user.email", "sample@example.com"),
            ("core.autocrlf", "false"),
            ("commit.gpgsign", "false"),
        ):
            git(folder, "config", key, value)
        return folder

    @staticmethod
    def commit(folder: Path, files: Dict[str, str]) -> None:
        for name, content in files.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        git(folder, "add", "-A")
        git(folder, "commit", "-q", "-m", "change")

    @staticmethod
    def push_branch(teammate: Path, branch: str, files: Dict[str, str]) -> None:
        git(teammate, "checkout", "-q", "-B", branch, "develop")
        if files:
            TestPullRequestChanges.commit(teammate, files)
        git(teammate, "push", "-q", "--force", "origin", branch)
        git(teammate, "checkout", "-q", "develop")

    @staticmethod
    def a_request(head: str, base: str = "develop") -> PullRequest:
        return PullRequest(number=7, address="https://example.test/pr/7", head=head, base=base)

    @staticmethod
    def read(root: Path, request: PullRequest) -> Optional[List[str]]:
        return asyncio.run(PullRequestChanges(root).files(request))

    @staticmethod
    def warnings(caplog: pytest.LogCaptureFixture) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    @pytest.fixture
    def teammate(self, tmp_path: Path) -> Path:
        remote = tmp_path / "remote.git"
        remote.mkdir()
        git(remote, "init", "-q", "--bare", "--initial-branch=develop")
        folder = self.a_repository(tmp_path / "teammate")
        git(folder, "remote", "add", "origin", str(remote))
        self.commit(folder, {"README.md": "# Sample\n"})
        git(folder, "push", "-q", "origin", "develop")
        return folder

    @pytest.fixture
    def pair(self, tmp_path: Path, teammate: Path) -> Pair:
        remote = tmp_path / "remote.git"
        clone = tmp_path / "clone"
        git(tmp_path, "clone", "-q", str(remote), str(clone))
        return Pair(origin=remote, clone=clone)

    def test_the_changed_paths_are_given_sorted_and_in_posix_form(self, teammate: Path, pair: Pair) -> None:
        self.push_branch(teammate, "feature/T1.02", {"src/a.py": "A = 1\n", "README.md": "# Changed\n"})
        assert self.read(pair.clone, self.a_request("feature/T1.02")) == ["README.md", "src/a.py"]

    def test_a_path_in_a_nested_folder_is_given_in_posix_form(self, teammate: Path, pair: Pair) -> None:
        self.push_branch(teammate, "feature/T1.02", {"src/x/y.py": "Y = 1\n"})
        assert self.read(pair.clone, self.a_request("feature/T1.02")) == ["src/x/y.py"]

    def test_a_head_that_changes_nothing_gives_no_path(self, teammate: Path, pair: Pair) -> None:
        self.push_branch(teammate, "feature/T1.02", {})
        assert self.read(pair.clone, self.a_request("feature/T1.02")) == []

    def test_what_the_base_changed_since_the_branch_began_is_not_listed(self, teammate: Path, pair: Pair) -> None:
        self.push_branch(teammate, "feature/T1.02", {"src/a.py": "A = 1\n"})
        self.commit(teammate, {"src/b.py": "B = 1\n"})
        git(teammate, "push", "-q", "origin", "develop")
        assert self.read(pair.clone, self.a_request("feature/T1.02")) == ["src/a.py"]

    def test_a_head_rewritten_since_the_last_read_is_read_again(self, teammate: Path, pair: Pair) -> None:
        self.push_branch(teammate, "feature/T1.02", {"src/a.py": "A = 1\n"})
        self.read(pair.clone, self.a_request("feature/T1.02"))
        self.push_branch(teammate, "feature/T1.02", {"src/c.py": "C = 1\n"})
        assert self.read(pair.clone, self.a_request("feature/T1.02")) == ["src/c.py"]

    @pytest.mark.parametrize(
        ("head", "base"),
        [("feature/T9.99", "develop"), ("feature/T1.02", "release/none")],
        ids=["unknown-head", "unknown-base"],
    )
    def test_a_branch_missing_on_the_remote_gives_none_and_one_warning(
        self, teammate: Path, pair: Pair, caplog: pytest.LogCaptureFixture, head: str, base: str
    ) -> None:
        self.push_branch(teammate, "feature/T1.02", {"src/a.py": "A = 1\n"})
        with caplog.at_level(logging.DEBUG):
            files = self.read(pair.clone, self.a_request(head, base))
        assert files is None
        warnings = self.warnings(caplog)
        assert len(warnings) == 1
        assert "7" in warnings[0]
        assert "feature/" not in warnings[0]

    def test_a_clone_with_no_remote_gives_none_and_one_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        lonely = self.a_repository(tmp_path / "lonely")
        self.commit(lonely, {"README.md": "# Sample\n"})
        with caplog.at_level(logging.DEBUG):
            files = self.read(lonely, self.a_request("feature/T1.02"))
        assert files is None
        assert len(self.warnings(caplog)) == 1

    def test_git_that_cannot_start_gives_none_and_one_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            files = self.read(tmp_path / "missing", self.a_request("feature/T1.02"))
        assert files is None
        assert len(self.warnings(caplog)) == 1
