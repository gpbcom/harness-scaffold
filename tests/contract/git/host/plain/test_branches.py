from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation


@pytest.mark.usefixtures("offline")
class TestPlainGitBranches:
    def test_list_branches_gives_the_heads_of_the_remote_with_their_commits(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "local-only")
        commit(clone, "never pushed")

        branches = asyncio.run(make_adapter(clone).list_branches())

        assert not isinstance(branches, Degradation)
        assert [branch.name for branch in branches] == ["develop", "main"]
        for branch in branches:
            assert branch.commit == git(clone, "rev-parse", f"refs/heads/{branch.name}")

    def test_list_branches_gives_the_local_branches_when_there_is_no_remote(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        lonely: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(lonely, "switch", "--create", "feature/one")
        commit(lonely, "work on one")

        branches = asyncio.run(make_adapter(lonely).list_branches())

        assert not isinstance(branches, Degradation)
        assert [branch.name for branch in branches] == ["feature/one", "main"]
        assert branches[0].commit == git(lonely, "rev-parse", "refs/heads/feature/one")

    def test_list_branches_falls_back_to_the_local_branches_when_the_remote_url_is_broken(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        tmp_path: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        git(clone, "switch", "--create", "local-only")
        commit(clone, "never pushed")
        git(clone, "remote", "set-url", "origin", str(tmp_path / "missing.git"))
        caplog.set_level(logging.DEBUG)

        branches = asyncio.run(make_adapter(clone).list_branches())

        assert not isinstance(branches, Degradation)
        assert [branch.name for branch in branches] == ["develop", "local-only", "main"]
        assert [record for record in caplog.records if record.levelno == logging.WARNING] != []

    def test_delete_branch_removes_a_short_lived_branch_from_the_remote(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        bare: Path,
        git: Callable[..., str],
        commit: Callable[[Path, str], str],
    ) -> None:
        git(clone, "switch", "--create", "feature/one")
        commit(clone, "work on one")
        adapter = make_adapter(clone)
        asyncio.run(adapter.push_branch("feature/one"))
        assert "feature/one" in git(bare, "branch", "--list", "feature/one")

        answer = asyncio.run(adapter.delete_branch("feature/one"))

        assert answer is None
        assert git(bare, "branch", "--list", "feature/one") == ""

    def test_delete_branch_with_no_remote_degrades(
        self, make_adapter: Callable[..., PlainGitAdapter], lonely: Path
    ) -> None:
        answer = asyncio.run(make_adapter(lonely).delete_branch("feature/one"))

        assert isinstance(answer, Degradation)
        assert answer.operation == "delete_branch"
        assert answer.off is False
