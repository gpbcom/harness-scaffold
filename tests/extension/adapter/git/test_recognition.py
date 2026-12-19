from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitHostCapability
from tests.contract.git.host.fake.host import FakeGitHost

Build = Callable[[GitConfig], GitHostAdapter]

BUILDS: Dict[str, Build] = {
    "github": lambda config: GitHubAdapter(config),
    "gitlab": lambda config: GitLabAdapter(config),
    "bitbucket": lambda config: BitbucketAdapter(config),
}

HOSTS: List[Tuple[str, str, str]] = [
    ("github", "github.com", "GitHub"),
    ("gitlab", "gitlab.com", "GitLab"),
    ("bitbucket", "bitbucket.org", "Bitbucket"),
]

CI_FILES: Dict[str, List[str]] = {
    "github": [".github/workflows/a.yaml", ".github/workflows/b.yml"],
    "gitlab": [".gitlab-ci.yml"],
    "bitbucket": ["bitbucket-pipelines.yml"],
}


def make_files(root: Path, names: List[str]) -> None:
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x: 1\n", encoding="utf-8")


class TestGitHostRecognition:
    @pytest.mark.parametrize(("kind", "host", "display"), HOSTS)
    def test_each_adapter_declares_its_host_and_its_name(
        self, git_config: GitConfig, kind: str, host: str, display: str
    ) -> None:
        adapter = BUILDS[kind](git_config)
        declared = (adapter.REMOTE_HOSTS, adapter.DISPLAY_NAME)
        assert declared == ((host,), display)

    @pytest.mark.parametrize(("kind", "host", "display"), HOSTS)
    @pytest.mark.parametrize("prefix", ["", "www.", "API.", "  "])
    def test_an_adapter_claims_its_host_and_a_sub_domain(
        self, git_config: GitConfig, kind: str, host: str, display: str, prefix: str
    ) -> None:
        assert BUILDS[kind](git_config).claims_remote(f"{prefix}{host}") is True

    @pytest.mark.parametrize(("kind", "host", "display"), HOSTS)
    def test_an_adapter_claims_an_upper_case_host(
        self, git_config: GitConfig, kind: str, host: str, display: str
    ) -> None:
        assert BUILDS[kind](git_config).claims_remote(host.upper()) is True

    @pytest.mark.parametrize("kind", ["github", "gitlab", "bitbucket"])
    @pytest.mark.parametrize("host", ["evilgithub.com", "github.com.example.org", ""])
    def test_an_adapter_refuses_a_look_alike_and_the_empty_string(
        self, git_config: GitConfig, kind: str, host: str
    ) -> None:
        assert BUILDS[kind](git_config).claims_remote(host) is False

    @pytest.mark.parametrize("host", ["gitlab.com", "bitbucket.org", "example.org"])
    def test_an_adapter_refuses_the_host_of_another(self, git_config: GitConfig, host: str) -> None:
        assert GitHubAdapter(git_config).claims_remote(host) is False

    def test_the_plain_adapter_claims_nothing_and_knows_no_ci_file(self, git_config: GitConfig, tmp_path: Path) -> None:
        adapter = PlainGitAdapter(git_config)
        make_files(tmp_path, [".github/workflows/a.yml", ".gitlab-ci.yml", "bitbucket-pipelines.yml"])
        assert adapter.REMOTE_HOSTS == ()
        assert adapter.CI_PATHS == ()
        assert adapter.DISPLAY_NAME == ""
        assert adapter.claims_remote("github.com") is False
        assert adapter.claims_remote("") is False
        assert adapter.ci_files(tmp_path) == []

    @pytest.mark.parametrize("kind", ["github", "gitlab", "bitbucket"])
    def test_ci_files_gives_the_existing_files_sorted(self, git_config: GitConfig, tmp_path: Path, kind: str) -> None:
        make_files(tmp_path, [*reversed(CI_FILES[kind]), "README.md", ".github/workflows/notes.txt", "other/ci.yml"])
        found = BUILDS[kind](git_config).ci_files(tmp_path)
        assert found == [tmp_path / name for name in sorted(CI_FILES[kind])]

    @pytest.mark.parametrize("kind", ["github", "gitlab", "bitbucket"])
    def test_ci_files_gives_nothing_in_an_empty_folder(self, git_config: GitConfig, tmp_path: Path, kind: str) -> None:
        assert BUILDS[kind](git_config).ci_files(tmp_path) == []

    @pytest.mark.parametrize("kind", ["github", "gitlab", "bitbucket"])
    def test_ci_files_changes_nothing(self, git_config: GitConfig, tmp_path: Path, kind: str) -> None:
        make_files(tmp_path, CI_FILES[kind])
        before = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))
        contents = {path: path.read_text(encoding="utf-8") for path in tmp_path.rglob("*") if path.is_file()}
        BUILDS[kind](git_config).ci_files(tmp_path)
        assert sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*")) == before
        assert {path: path.read_text(encoding="utf-8") for path in tmp_path.rglob("*") if path.is_file()} == contents

    def test_ci_files_gives_each_file_once(self, git_config: GitConfig, tmp_path: Path) -> None:
        make_files(tmp_path, [".github/workflows/a.yml"])
        found = GitHubAdapter(git_config).ci_files(tmp_path)
        assert found == [tmp_path / ".github/workflows/a.yml"]

    def test_an_adapter_that_declares_nothing_keeps_the_defaults(self, git_config: GitConfig, tmp_path: Path) -> None:
        make_files(tmp_path, [".github/workflows/a.yml"])
        adapter = FakeGitHost(git_config)
        assert adapter.DISPLAY_NAME == ""
        assert adapter.REMOTE_HOSTS == ()
        assert adapter.CI_PATHS == ()
        assert adapter.claims_remote("github.com") is False
        assert adapter.ci_files(tmp_path) == []

    def test_the_new_members_leave_the_operations_and_the_contract_unchanged(self) -> None:
        assert len(GitHostAdapter.OPERATIONS) == 27
        assert "claims_remote" not in GitHostAdapter.OPERATIONS
        assert "ci_files" not in GitHostAdapter.OPERATIONS
        assert GitHostAdapter.CONTRACT.operations == list(GitHostAdapter.OPERATIONS)
        assert GitHostAdapter.CONTRACT.interface_versions == ["1"]
        assert GitHostAdapter.INTERFACE_VERSION == "1"
        assert GitHostCapability.PIPELINE in GitHubAdapter.CAPABILITIES
