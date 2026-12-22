from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

import pytest

from hscaffold.model.module.board.release.enums import ChangeKind
from hscaffold.module.board.release.exception import SEReleaseBranchNotPushed
from hscaffold.module.board.release.history.history import ReleaseHistory
from tests.module.board.release.sample_release import SampleRelease


class TestReleaseHistory:
    def test_the_tags_are_the_version_tags(self, tmp_path: Path) -> None:
        history = ReleaseHistory(SampleRelease().create(tmp_path))

        assert asyncio.run(history.tags()) == ["v1.1.0"]

    def test_the_changes_since_a_tag_are_the_merges_oldest_first(self, tmp_path: Path) -> None:
        history = ReleaseHistory(SampleRelease().create(tmp_path))

        changes = asyncio.run(history.changes("v1.1.0", "develop"))

        assert [change.number for change in changes] == [11, 12, 13]
        assert [change.kind for change in changes] == [ChangeKind.FEATURE, ChangeKind.BUGFIX, ChangeKind.OTHER]
        assert [change.branch for change in changes] == ["feature/T1.01", "bugfix/fix-login", None]

    def test_the_title_of_a_github_merge_is_taken_from_its_body(self, tmp_path: Path) -> None:
        history = ReleaseHistory(SampleRelease().create(tmp_path))

        changes = asyncio.run(history.changes("v1.1.0", "develop"))

        assert changes[0].title == "T1.01: merge feature/T1.01 into develop (#11)"
        assert changes[1].title == "Fix the login"
        assert changes[2].title == "Merge branch other-work (#13)"

    def test_the_changes_without_a_tag_include_every_merge(self, tmp_path: Path) -> None:
        history = ReleaseHistory(SampleRelease().create(tmp_path))

        changes = asyncio.run(history.changes(None, "develop"))

        assert [change.number for change in changes] == [11, 12, 13]

    def test_a_missing_branch_is_not_pushed(self, tmp_path: Path) -> None:
        history = ReleaseHistory(SampleRelease().create(tmp_path))

        with pytest.raises(SEReleaseBranchNotPushed):
            asyncio.run(history.head("missing"))

    def test_the_head_is_the_commit_of_the_branch(self, tmp_path: Path) -> None:
        repository = SampleRelease().create(tmp_path)
        expected = subprocess.run(
            ["git", "rev-parse", "develop"], cwd=repository, check=True, capture_output=True, text=True
        ).stdout.strip()

        assert asyncio.run(ReleaseHistory(repository).head("develop")) == expected

    def test_a_branch_with_no_remote_is_not_pushed(self, tmp_path: Path) -> None:
        history = ReleaseHistory(SampleRelease().create(tmp_path))

        assert asyncio.run(history.pushed("develop")) is False

    def test_a_branch_pushed_to_a_remote_is_pushed(self, tmp_path: Path) -> None:
        repository = SampleRelease().create(tmp_path)
        remote = tmp_path / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True, capture_output=True)
        subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=repository, check=True)
        subprocess.run(["git", "push", "-q", "origin", "develop"], cwd=repository, check=True, capture_output=True)

        assert asyncio.run(ReleaseHistory(repository).pushed("develop")) is True

    def test_a_branch_ahead_of_its_remote_is_not_pushed(self, tmp_path: Path) -> None:
        repository = SampleRelease().create(tmp_path)
        remote = tmp_path / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True, capture_output=True)
        subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=repository, check=True)
        subprocess.run(["git", "push", "-q", "origin", "develop"], cwd=repository, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-q", "--allow-empty", "-m", "Ahead"], cwd=repository, check=True, capture_output=True
        )

        assert asyncio.run(ReleaseHistory(repository).pushed("develop")) is False
