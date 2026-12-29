from __future__ import annotations

# Standard library imports
import asyncio
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.scan.host.host import HostFinder
from hscaffold.module.adoption.scan.language.language import LanguageFinder
from hscaffold.module.adoption.scan.place.place import PlaceFinder
from hscaffold.module.adoption.scan.scan import ProjectScan
from hscaffold.module.adoption.scan.tool.tool import ToolFinder
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


def registry() -> Registry:
    return Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def snapshot(root: Path) -> Dict[str, Tuple[int, int, bytes]]:
    state: Dict[str, Tuple[int, int, bytes]] = {}
    for path in sorted(root.rglob("*")):
        status = path.lstat()
        content = path.read_bytes() if path.is_file() else b""
        state[path.relative_to(root).as_posix()] = (status.st_size, status.st_mtime_ns, content)
    return state


def run(root: Path, clock: Optional[Callable[[], float]] = None) -> ScanResult:
    return asyncio.run(ProjectScan(root, registry(), clock).scan())


@pytest.fixture
def project(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    git(tmp_path, "remote", "add", "origin", "https://github.com/acme/shop.git")
    write(tmp_path, "package.json", '{"name": "shop", "version": "1.0.0"}\n')
    write(tmp_path, "src/index.ts", "export const shop = 1;\n")
    write(tmp_path, ".github/workflows/ci.yml", "name: ci\non: push\n")
    write(tmp_path, ".github/CODEOWNERS", "* @acme/owners\n")
    write(tmp_path, "CLAUDE.md", "# Rules\n")
    write(tmp_path, ".husky/pre-commit", "npm test\n")
    write(tmp_path, ".pre-commit-config.yaml", "repos: []\n")
    write(tmp_path, "docs/specs/README.md", "# Specifications\n")
    return tmp_path


@pytest.fixture
def unreadable(project: Path) -> Iterator[Path]:
    if sys.platform == "win32" or os.geteuid() == 0:
        pytest.skip("Permissions are not enforced for this user, so a folder cannot be made unreadable.")
    folder = project / "locked"
    folder.mkdir()
    write(folder, "inside.txt", "secret\n")
    folder.chmod(0)
    yield folder
    folder.chmod(0o755)


class TestProjectScan:
    def test_a_typescript_project_fills_the_languages(self, project: Path) -> None:
        result = run(project)

        assert result.root == project
        assert "typescript" in [language.id for language in result.languages]

    def test_a_project_with_a_remote_fills_the_host(self, project: Path) -> None:
        result = run(project)

        assert result.host is not None
        assert result.host.adapter_id == "github"
        assert result.host.remote == "origin"
        assert result.host.address == "github.com/acme/shop"

    def test_a_ci_file_fills_the_ci_files(self, project: Path) -> None:
        result = run(project)

        assert [Path(finding.path).name for finding in result.ci_files] == ["ci.yml"]

    def test_a_claude_file_fills_the_ai_tools(self, project: Path) -> None:
        result = run(project)

        assert [tool for tool in result.ai_tools if "CLAUDE.md" in [Path(file.path).name for file in tool.files]]

    def test_a_hook_fills_the_hooks(self, project: Path) -> None:
        result = run(project)

        assert result.hooks

    def test_a_codeowners_file_fills_the_code_owners(self, project: Path) -> None:
        result = run(project)

        assert result.code_owners

    def test_a_specifications_folder_fills_the_specifications(self, project: Path) -> None:
        result = run(project)

        assert result.specifications

    def test_the_places_are_the_ones_of_the_place_finder(self, project: Path) -> None:
        result = run(project)
        tree = ProjectTree(project)
        places = PlaceFinder(tree)

        assert result.hooks == places.hooks()
        assert result.code_owners == places.code_owners()
        assert result.specifications == places.specifications()
        assert result.front_ends == places.front_ends(LanguageFinder(registry(), tree).find())

    def test_a_scanned_project_is_not_empty(self, project: Path) -> None:
        assert not run(project).is_empty()

    def test_the_duration_comes_from_the_clock_given(self, project: Path) -> None:
        readings = iter([10.0, 12.5])

        result = run(project, lambda: next(readings))

        assert result.duration_s == pytest.approx(2.5)

    def test_the_clock_is_read_once_before_and_once_after(self, project: Path) -> None:
        readings: List[float] = []

        def clock() -> float:
            readings.append(float(len(readings)))
            return readings[-1]

        run(project, clock)

        assert len(readings) == 2

    def test_an_empty_folder_gives_an_empty_result(self, tmp_path: Path) -> None:
        result = run(tmp_path)

        assert result.is_empty()

    def test_the_default_registry_and_clock_scan_a_project(self, project: Path) -> None:
        result = asyncio.run(ProjectScan(project).scan())

        assert result.duration_s >= 0
        assert "typescript" in [language.id for language in result.languages]

    def test_the_scan_changes_nothing_in_the_folder(self, project: Path) -> None:
        before = snapshot(project)

        run(project)

        assert snapshot(project) == before

    def test_the_scan_of_an_empty_folder_changes_nothing(self, tmp_path: Path) -> None:
        before = snapshot(tmp_path)

        run(tmp_path)

        assert snapshot(tmp_path) == before

    def test_an_unreadable_folder_is_a_gap_and_the_scan_ends(self, project: Path, unreadable: Path) -> None:
        result = run(project)

        assert result.gaps
        assert "typescript" in [language.id for language in result.languages]

    def test_the_gaps_of_every_finder_are_in_the_result_each_once(self, project: Path, unreadable: Path) -> None:
        result = run(project)
        tree = ProjectTree(project)
        languages = LanguageFinder(registry(), tree)
        languages.find()
        tools = ToolFinder(registry(), tree)
        tools.find()
        hosts = HostFinder(registry(), tree)
        asyncio.run(hosts.host())
        expected = [*tree.gaps, *languages.gaps, *tools.gaps, *hosts.gaps]

        found = [gap.model_dump_json() for gap in result.gaps]

        assert expected
        assert len(found) == len(set(found))
        for gap in expected:
            assert found.count(gap.model_dump_json()) == 1
