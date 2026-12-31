from __future__ import annotations

# Standard library imports
import asyncio
import socket
import subprocess
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubBranches:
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

    def test_list_branches_follows_every_page(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        next_page = '<{site}/api/v3/repos/octo/demo/branches?page=2>; rel="next"'
        server = replay(
            [
                exchange(
                    "GET",
                    "/repos/octo/demo/branches",
                    headers={"Link": next_page},
                    body=[{"name": "develop", "commit": {"sha": "a" * 40}}],
                ),
                exchange(
                    "GET",
                    "/repos/octo/demo/branches",
                    query={"page": "2"},
                    body=[{"name": "feature-x", "commit": {"sha": "b" * 40}}],
                ),
            ]
        )

        found = asyncio.run(adapter(server.site).list_branches())

        assert isinstance(found, list)
        assert [branch.name for branch in found] == ["develop", "feature-x"]
        assert [branch.commit for branch in found] == ["a" * 40, "b" * 40]

    def test_an_unreachable_host_degrades_list_branches(self, adapter: Callable[..., GitHubAdapter]) -> None:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]

        found = asyncio.run(adapter(f"http://127.0.0.1:{port}").list_branches())

        assert isinstance(found, Degradation)
        assert found.operation == "list_branches"

    def test_delete_branch_sends_the_delete_of_the_ref(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        server = replay([exchange("DELETE", "/repos/octo/demo/git/refs/heads/fix-typo", status=204)])

        done = asyncio.run(adapter(server.site).delete_branch("fix-typo"))

        assert done is None
        assert calls(server) == ["DELETE /repos/octo/demo/git/refs/heads/fix-typo"]

    def test_a_refused_delete_is_a_degradation_and_keeps_the_branch(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay(
            [
                exchange(
                    "DELETE",
                    "/repos/octo/demo/git/refs/heads/fix-typo",
                    status=422,
                    body={"message": "Reference does not exist"},
                )
            ]
        )

        done = asyncio.run(adapter(server.site).delete_branch("fix-typo"))

        assert isinstance(done, Degradation)
        assert done.operation == "delete_branch"

    def test_push_branch_pushes_to_the_local_origin_and_returns_the_branch_and_its_sha(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
        tmp_path: Path,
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
        server = replay([])

        pushed = asyncio.run(adapter(server.site, folder=clone).push_branch("feature/x"))

        assert isinstance(pushed, GitBranch)
        assert pushed.name == "feature/x"
        assert pushed.commit == sha
        assert self._git(origin, "rev-parse", "feature/x") == sha
        assert server.requests == []
