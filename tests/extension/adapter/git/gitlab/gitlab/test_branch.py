from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostRefusedError,
    SEGitHostReservedError,
)
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabAdapterBranches:
    def _git(self, folder: Path, *arguments: str) -> str:
        done = subprocess.run(
            [
                "git",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                "-c",
                "commit.gpgsign=false",
                *arguments,
            ],
            cwd=folder,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return done.stdout.strip()

    def test_a_branch_is_pushed_to_the_local_origin_and_comes_back_with_its_sha(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        origin = tmp_path / "origin.git"
        clone = tmp_path / "clone"
        origin.mkdir()
        clone.mkdir()
        self._git(origin, "init", "--bare")
        self._git(clone, "init")
        self._git(clone, "remote", "add", "origin", str(origin))
        self._git(clone, "checkout", "-b", "feature/x")
        self._git(clone, "commit", "--allow-empty", "-m", "First.")
        sha = self._git(clone, "rev-parse", "feature/x")
        monkeypatch.chdir(clone)
        server = serve("branch")

        pushed = asyncio.run(adapter(server).push_branch("feature/x"))

        assert isinstance(pushed, GitBranch)
        assert (pushed.name, pushed.commit) == ("feature/x", sha)
        assert self._git(origin, "rev-parse", "feature/x") == sha
        assert server.received == []

    def test_a_failed_push_is_a_refusal_of_the_host(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        self._git(tmp_path, "init")
        self._git(tmp_path, "checkout", "-b", "feature/x")
        self._git(tmp_path, "commit", "--allow-empty", "-m", "First.")
        monkeypatch.chdir(tmp_path)
        server = serve("branch")

        with pytest.raises(SEGitHostRefusedError):
            asyncio.run(adapter(server).push_branch("feature/x"))

    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_a_long_lived_branch_is_refused_for_push_and_delete(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        branch: str,
    ) -> None:
        server = serve("branch")
        gitlab = adapter(server, GitCaller.PERSON)

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(gitlab.push_branch(branch))
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(gitlab.delete_branch(branch))

        assert server.received == []

    def test_the_branches_are_listed_with_their_commits(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("branch")

        listed = asyncio.run(adapter(server).list_branches())

        assert isinstance(listed, list)
        assert [(item.name, item.commit) for item in listed] == [("develop", "a" * 40), ("feature/x", "b" * 40)]

    def test_a_branch_is_deleted_with_its_name_percent_encoded(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("branch")

        done = asyncio.run(adapter(server).delete_branch("fix/typo"))

        assert done is None
        assert paths(server) == [f"DELETE {project}/repository/branches/fix%2Ftypo"]

    def test_a_branch_that_is_already_gone_is_deleted_without_a_degradation(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("branch")

        assert asyncio.run(adapter(server).delete_branch("gone")) is None

    def test_a_refused_delete_is_a_degradation_that_keeps_the_branch(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("branch")

        done = asyncio.run(adapter(server).delete_branch("kept"))

        assert isinstance(done, Degradation)
        assert done.operation == "delete_branch"
        assert done.reason
        assert done.instead == "The branch is kept: delete it on GitLab by hand."

    def test_a_protection_is_read_from_the_branch_the_project_the_approval_rules_and_the_push_rule(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("branch")

        found = asyncio.run(adapter(server).read_branch_protection("develop"))

        assert isinstance(found, BranchProtection)
        assert found.branch == "develop"
        assert found.required_approvals == 2
        assert found.force_push_allowed is False
        assert found.signed_commits is True
        assert paths(server) == [
            f"GET {project}/protected_branches/develop",
            f"GET {project}",
            f"GET {project}/approval_rules",
            f"GET {project}/push_rule",
        ]

    def test_an_unprotected_branch_is_still_read(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("branch")

        found = asyncio.run(adapter(server).read_branch_protection("open-branch"))

        assert isinstance(found, BranchProtection)
        assert found.branch == "open-branch"

    def test_a_refused_read_is_a_degradation_to_read_the_settings_by_hand(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("branch")

        done = asyncio.run(adapter(server).read_branch_protection("locked"))

        assert isinstance(done, Degradation)
        assert done.operation == "read_branch_protection"
        assert done.reason
        assert done.instead == "Read the protection in the project's settings on GitLab."

    def test_a_protection_without_checks_approvals_or_signatures_is_set(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("branch")

        done = asyncio.run(
            adapter(server, GitCaller.PERSON).set_branch_protection("release", BranchProtection(branch="release"))
        )

        assert done is None
        assert paths(server) == [
            f"GET {project}/protected_branches/release",
            f"POST {project}/protected_branches",
        ]
        assert {"name": "release", "allow_force_push": False} in sent(server)

    @pytest.mark.parametrize(
        "rules",
        [
            BranchProtection(branch="release", required_checks=["ci"]),
            BranchProtection(branch="release", required_approvals=1),
            BranchProtection(branch="release", signed_commits=True),
        ],
    )
    def test_a_protection_that_asks_what_gitlab_cannot_set_is_a_degradation(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        rules: BranchProtection,
    ) -> None:
        server = serve("branch")

        done = asyncio.run(adapter(server, GitCaller.PERSON).set_branch_protection("release", rules))

        assert isinstance(done, Degradation)
        assert done.operation == "set_branch_protection"
        assert done.reason.startswith("GitLab does not set")
        assert done.instead == "Set them in the project's merge request approvals and push rules on GitLab."

    def test_an_already_protected_branch_is_patched_and_never_deleted(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("branch")

        done = asyncio.run(
            adapter(server, GitCaller.PERSON).set_branch_protection("guarded", BranchProtection(branch="guarded"))
        )

        assert done is None
        assert paths(server) == [
            f"GET {project}/protected_branches/guarded",
            f"PATCH {project}/protected_branches/guarded",
        ]
        assert sent(server) == [{"allow_force_push": False}]

    def test_a_failed_write_never_leaves_the_branch_unprotected(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
    ) -> None:
        server = serve("branch")

        with pytest.raises(SEGitHostError):
            asyncio.run(
                adapter(server, GitCaller.PERSON).set_branch_protection("broken", BranchProtection(branch="broken"))
            )

        assert not [entry for entry in paths(server) if entry.startswith("DELETE")]
