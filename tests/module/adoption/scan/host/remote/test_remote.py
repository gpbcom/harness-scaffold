from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.module.adoption.scan.host.remote.remote import RemoteReader


class TestRemoteReader:
    def _git(self, root: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)

    def _repository(self, root: Path, remotes: List[List[str]]) -> Path:
        root.mkdir(parents=True, exist_ok=True)
        self._git(root, "init", "-q")
        for name, url in remotes:
            self._git(root, "remote", "add", name, url)
        return root

    def _read(self, root: Path, process: Optional[GitProcess] = None) -> HostFinding:
        return asyncio.run(RemoteReader(root, process).read())

    @pytest.mark.parametrize(
        ("url", "address"),
        [
            ("https://github.com/acme/widgets", "github.com/acme/widgets"),
            ("https://github.com/acme/widgets.git", "github.com/acme/widgets"),
            ("http://git.example.org/team/sub/repo.git", "git.example.org/team/sub/repo"),
            ("https://git.example.org:8443/acme/widgets.git", "git.example.org/acme/widgets"),
            ("ssh://git@gitlab.com/acme/widgets.git", "gitlab.com/acme/widgets"),
            ("ssh://git@gitlab.com:2222/acme/widgets.git", "gitlab.com/acme/widgets"),
            ("git@bitbucket.org:acme/widgets.git", "bitbucket.org/acme/widgets"),
            ("git@bitbucket.org:acme/widgets", "bitbucket.org/acme/widgets"),
            ("https://github.com/acme/widgets.git?ref=main", "github.com/acme/widgets"),
        ],
    )
    def test_an_address_is_reduced_to_its_host_and_path(self, tmp_path: Path, url: str, address: str) -> None:
        root = self._repository(tmp_path / "project", [["origin", url]])
        assert self._read(root) == HostFinding(remote="origin", address=address)

    def test_the_finding_names_no_adapter(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path / "project", [["origin", "https://github.com/acme/widgets.git"]])
        finding = self._read(root)
        assert (finding.adapter_id, finding.adapter_name) == (None, None)

    def test_origin_is_preferred_over_another_remote(self, tmp_path: Path) -> None:
        root = self._repository(
            tmp_path / "project",
            [["alpha", "https://gitlab.com/a/b.git"], ["origin", "https://github.com/acme/widgets.git"]],
        )
        assert self._read(root) == HostFinding(remote="origin", address="github.com/acme/widgets")

    def test_without_origin_the_first_remote_by_name_is_read(self, tmp_path: Path) -> None:
        root = self._repository(
            tmp_path / "project",
            [["zeta", "https://gitlab.com/z/z.git"], ["beta", "https://github.com/b/b.git"]],
        )
        assert self._read(root) == HostFinding(remote="beta", address="github.com/b/b")

    def test_a_local_path_remote_has_no_address(self, tmp_path: Path) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        root = self._repository(tmp_path / "project", [["origin", str(elsewhere)]])
        assert self._read(root) == HostFinding(remote="origin", address=None)

    def test_a_file_url_remote_has_no_address(self, tmp_path: Path) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        root = self._repository(tmp_path / "project", [["origin", elsewhere.as_uri()]])
        assert self._read(root) == HostFinding(remote="origin", address=None)

    @pytest.mark.parametrize(
        ("url", "secret"),
        [
            ("https://octocat:hunter2pass@github.com/acme/widgets.git", "hunter2pass"),
            ("https://ghp_t0kenvalue123@github.com/acme/widgets.git", "ghp_t0kenvalue123"),
            ("https://oauth2:glpat-secretvalue@gitlab.com/acme/widgets.git", "glpat-secretvalue"),
            ("ssh://deploy-user@git.example.org:2222/acme/widgets.git", "deploy-user"),
            ("https://git.example.org/acme/widgets.git?token=querysecret", "querysecret"),
        ],
    )
    def test_a_credential_in_the_address_is_in_neither_the_answer_nor_the_log(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, url: str, secret: str
    ) -> None:
        root = self._repository(tmp_path / "project", [["origin", url]])
        caplog.set_level(logging.DEBUG)
        finding = self._read(root)
        assert secret not in finding.model_dump_json()
        assert secret not in repr(finding)
        assert secret not in caplog.text

    def test_a_repository_with_no_remote_gives_an_empty_finding(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path / "project", [])
        assert self._read(root) == HostFinding()

    def test_a_folder_that_is_no_repository_gives_an_empty_finding(self, tmp_path: Path) -> None:
        root = tmp_path / "plain"
        root.mkdir()
        assert self._read(root) == HostFinding()

    def test_a_broken_repository_raises_a_git_error(self, tmp_path: Path) -> None:
        root = tmp_path / "broken"
        (root / ".git").mkdir(parents=True)
        with pytest.raises(SEGitError):
            self._read(root)

    def test_a_missing_git_raises_a_git_error_in_a_repository(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path / "project", [["origin", "https://github.com/acme/widgets.git"]])
        with pytest.raises(SEGitError):
            self._read(root, GitProcess(executable=str(tmp_path / "no-such-git")))

    def test_the_preferred_remote_is_origin(self) -> None:
        assert RemoteReader.PREFERRED == "origin"
