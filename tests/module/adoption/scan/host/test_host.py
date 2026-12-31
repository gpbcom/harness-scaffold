from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
import sys
from pathlib import Path
from typing import Callable, Iterator, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.module.adoption.scan.host.host import HostFinder
from hscaffold.module.adoption.scan.host.remote.remote import RemoteReader
from hscaffold.module.adoption.scan.tree.tree import ProjectTree
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestHostFinder:
    SOURCE = """
class {cls}:
    INTERFACE_VERSION = "2"
    DISPLAY_NAME = "{display}"

    def __init__(self, config, caller, logger=None):
        self.config = config

    def claims_remote(self, host):
        {claim}

    def ci_files(self, root):
        return [path for path in sorted(root.glob("{ci}"))]


for operation in {operations}:
    if not hasattr({cls}, operation):
        setattr({cls}, operation, lambda self, *arguments: None)
"""

    @pytest.fixture
    def site(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
        folder = tmp_path / "site"
        folder.mkdir()
        monkeypatch.syspath_prepend(str(folder))
        yield folder
        root = str(folder.resolve())
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            if file and str(Path(file).resolve()).startswith(root):
                del sys.modules[name]

    @pytest.fixture
    def install(self, site: Path) -> Callable[[str, str, str, str, str], None]:
        def build(name: str, display: str, claim: str, ci: str = "never-there.yml", package: str = "") -> None:
            module = f"adapter_{name}"
            operations = GitHostAdapter.CONTRACT.operations
            source = self.SOURCE.format(cls="Adapter", display=display, claim=claim, ci=ci, operations=operations)
            ThrowAwayPackage(site, package or f"hscaffold-{name}").module(module, source).declare(
                RegistryKind.GIT_HOST.group, name, f"{module}:Adapter"
            ).install()

        return build

    def _git(self, root: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)

    def _project(self, root: Path, url: Optional[str]) -> Path:
        root.mkdir(parents=True, exist_ok=True)
        self._git(root, "init", "-q")
        if url:
            self._git(root, "remote", "add", "origin", url)
        return root

    def _find(self, finder: HostFinder) -> Optional[HostFinding]:
        return asyncio.run(finder.host())

    def _finder(self, root: Path, reader: Optional[RemoteReader] = None) -> HostFinder:
        return HostFinder(Registry([GitHostAdapter.CONTRACT]), ProjectTree(root), reader)

    def _text(self, finder: HostFinder) -> str:
        return " ".join(f"{gap.subject} {gap.reason}" for gap in finder.gaps).lower()

    @pytest.mark.parametrize(
        ("url", "adapter_id", "adapter_name", "address"),
        [
            ("https://github.com/acme/widgets.git", "github", "GitHub", "github.com/acme/widgets"),
            ("git@github.com:acme/widgets.git", "github", "GitHub", "github.com/acme/widgets"),
            ("https://gitlab.com/acme/widgets.git", "gitlab", "GitLab", "gitlab.com/acme/widgets"),
            ("https://git.gitlab.com/acme/widgets.git", "gitlab", "GitLab", "git.gitlab.com/acme/widgets"),
            ("git@bitbucket.org:acme/widgets.git", "bitbucket", "Bitbucket", "bitbucket.org/acme/widgets"),
        ],
    )
    def test_each_shipped_host_is_claimed_by_its_adapter(
        self, tmp_path: Path, url: str, adapter_id: str, adapter_name: str, address: str
    ) -> None:
        finder = self._finder(self._project(tmp_path / "project", url))
        assert self._find(finder) == HostFinding(
            adapter_id=adapter_id, adapter_name=adapter_name, remote="origin", address=address
        )
        assert finder.gaps == []

    def test_an_unclaimed_host_is_given_with_its_address_and_no_adapter(self, tmp_path: Path) -> None:
        finder = self._finder(self._project(tmp_path / "project", "https://git.example.org/acme/widgets.git"))
        assert self._find(finder) == HostFinding(remote="origin", address="git.example.org/acme/widgets")
        assert finder.gaps == []

    def test_a_local_remote_is_given_with_no_adapter_and_no_address(self, tmp_path: Path) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        finder = self._finder(self._project(tmp_path / "project", str(elsewhere)))
        assert self._find(finder) == HostFinding(remote="origin")

    def test_a_project_with_no_remote_gives_an_empty_finding(self, tmp_path: Path) -> None:
        finder = self._finder(self._project(tmp_path / "project", None))
        assert self._find(finder) == HostFinding()
        assert finder.gaps == []

    def test_a_folder_that_is_no_repository_gives_an_empty_finding(self, tmp_path: Path) -> None:
        root = tmp_path / "plain"
        root.mkdir()
        assert self._find(self._finder(root)) == HostFinding()

    def test_a_third_party_adapter_claims_its_host(self, tmp_path: Path, install: Callable[..., None]) -> None:
        install("acme", "Acme Forge", "return host == 'forge.acme.test'")
        finder = self._finder(self._project(tmp_path / "project", "https://forge.acme.test/team/repo.git"))
        assert self._find(finder) == HostFinding(
            adapter_id="acme", adapter_name="Acme Forge", remote="origin", address="forge.acme.test/team/repo"
        )
        assert finder.gaps == []

    def test_an_adapter_with_no_display_name_is_named_by_its_registered_name(
        self, tmp_path: Path, install: Callable[..., None]
    ) -> None:
        install("acme", "", "return host == 'forge.acme.test'")
        finder = self._finder(self._project(tmp_path / "project", "https://forge.acme.test/team/repo.git"))
        found = self._find(finder)
        assert found is not None
        assert (found.adapter_id, found.adapter_name) == ("acme", "acme")

    def test_an_adapter_that_raises_leaves_a_gap_and_the_others_are_asked(
        self, tmp_path: Path, install: Callable[..., None]
    ) -> None:
        install("broken", "Broken Forge", "raise RuntimeError('boom')")
        finder = self._finder(self._project(tmp_path / "project", "https://github.com/acme/widgets.git"))
        found = self._find(finder)
        assert found is not None
        assert found.adapter_id == "github"
        assert [gap.part for gap in finder.gaps] == [ScanPart.GIT_HOST]
        assert "broken" in self._text(finder)

    def test_a_host_nobody_else_claims_is_none_when_an_adapter_raised(
        self, tmp_path: Path, install: Callable[..., None]
    ) -> None:
        install("broken", "Broken Forge", "raise RuntimeError('boom')")
        finder = self._finder(self._project(tmp_path / "project", "https://git.example.org/acme/widgets.git"))
        assert self._find(finder) is None
        assert ScanPart.GIT_HOST in [gap.part for gap in finder.gaps]

    def test_two_adapters_claiming_one_remote_give_none_and_a_gap_naming_both(
        self, tmp_path: Path, install: Callable[..., None]
    ) -> None:
        install("twin", "Twin", "return host == 'github.com'")
        finder = self._finder(self._project(tmp_path / "project", "https://github.com/acme/widgets.git"))
        assert self._find(finder) is None
        assert [gap.part for gap in finder.gaps] == [ScanPart.GIT_HOST]
        text = self._text(finder)
        assert "github" in text
        assert "twin" in text

    def test_a_failing_git_gives_none_and_a_gap(self, tmp_path: Path) -> None:
        root = self._project(tmp_path / "project", "https://github.com/acme/widgets.git")
        reader = RemoteReader(root, GitProcess(executable=str(tmp_path / "no-such-git")))
        finder = self._finder(root, reader)
        assert self._find(finder) is None
        assert [gap.part for gap in finder.gaps] == [ScanPart.GIT_HOST]

    def test_a_broken_repository_gives_none_and_a_gap(self, tmp_path: Path) -> None:
        root = tmp_path / "broken"
        (root / ".git").mkdir(parents=True)
        finder = self._finder(root)
        assert self._find(finder) is None
        assert [gap.part for gap in finder.gaps] == [ScanPart.GIT_HOST]

    def test_the_ci_files_come_with_the_adapter_that_named_them(self, tmp_path: Path) -> None:
        root = self._project(tmp_path / "project", None)
        (root / ".github" / "workflows").mkdir(parents=True)
        (root / ".github" / "workflows" / "ci.yml").write_text("on: push\n", encoding="utf-8")
        (root / ".gitlab-ci.yml").write_text("stages: []\n", encoding="utf-8")
        (root / "bitbucket-pipelines.yml").write_text("pipelines: {}\n", encoding="utf-8")
        found = self._finder(root).ci_files()
        assert [(item.path, item.found_by) for item in found] == [
            (".github/workflows/ci.yml", "GitHub"),
            (".gitlab-ci.yml", "GitLab"),
            ("bitbucket-pipelines.yml", "Bitbucket"),
        ]

    def test_a_third_party_adapter_names_its_ci_files(self, tmp_path: Path, install: Callable[..., None]) -> None:
        install("acme", "Acme Forge", "return False", ci="acme-ci.yml")
        root = self._project(tmp_path / "project", None)
        (root / "acme-ci.yml").write_text("run: all\n", encoding="utf-8")
        found: List[FileFinding] = self._finder(root).ci_files()
        assert [(item.path, item.found_by) for item in found] == [("acme-ci.yml", "Acme Forge")]

    def test_a_project_with_no_ci_file_gives_an_empty_list(self, tmp_path: Path) -> None:
        assert self._finder(self._project(tmp_path / "project", None)).ci_files() == []
