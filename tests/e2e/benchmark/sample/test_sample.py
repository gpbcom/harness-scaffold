from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from shutil import which
from subprocess import CompletedProcess, run
from typing import ClassVar, Dict, List, Tuple

import pytest
import yaml

from tests.e2e.benchmark.sample.sample import SampleProject


@pytest.mark.skipif(which("git") is None, reason="git is not on the PATH")
class TestSampleProject:
    KINDS: ClassVar[Tuple[str, ...]] = (
        "vague-word",
        "placeholder",
        "contradictions",
        "terminology-drift",
        "corpus-meaning",
    )
    CORPUS_KINDS: ClassVar[Tuple[str, ...]] = ("contradictions", "terminology-drift", "corpus-meaning")
    EXISTING_FILES: ClassVar[Tuple[str, ...]] = (
        "BRIEF.md",
        "README.md",
        "doc/requirements.md",
        "pyproject.toml",
        "src/ledger/ledger.py",
        "test/test_ledger.py",
    )

    def _files(self, root: Path) -> List[str]:
        relative = (path.relative_to(root) for path in root.rglob("*") if path.is_file())
        return sorted(path.as_posix() for path in relative if ".git" not in path.parts)

    def _git(self, root: Path, *arguments: str) -> str:
        return run(["git", "-C", str(root), *arguments], capture_output=True, text=True, check=True).stdout

    def _seeded(self, name: str) -> List[Dict[str, str]]:
        return yaml.safe_load(SampleProject(name).seeded().read_text(encoding="utf-8"))

    def _pytest(self, project: Path, target: Path) -> CompletedProcess[str]:
        environment = {**os.environ, "PYTHONPATH": os.pathsep.join([str(project / "src"), str(project)])}
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--rootdir={target}", str(target)]
        return run(command, cwd=target, env=environment, capture_output=True, text=True, check=False)

    def test_the_names_are_the_new_and_the_existing_sample(self) -> None:
        assert SampleProject.NAMES == ("new", "existing")

    def test_an_unknown_name_is_refused(self) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            SampleProject("legacy")

    @pytest.mark.parametrize(
        ("stored", "copied"),
        [
            ("test-monthly.py.txt", "test_monthly.py"),
            ("test-ledger.py.txt", "test_ledger.py"),
            ("README.md.txt", "README.md"),
            ("pyproject.toml.txt", "pyproject.toml"),
        ],
    )
    def test_a_stored_name_loses_its_suffix_and_a_python_file_takes_underscores(self, stored: str, copied: str) -> None:
        assert SampleProject("existing").stored_name(stored) == copied

    def test_copying_the_existing_sample_writes_its_project_and_its_brief(self, tmp_path: Path) -> None:
        sample = SampleProject("existing")

        copy = sample.copy(tmp_path)

        assert copy == tmp_path
        assert self._files(copy) == sorted(self.EXISTING_FILES)
        assert (copy / "BRIEF.md").read_text(encoding="utf-8") == sample.brief()

    def test_copying_the_new_sample_writes_only_its_brief(self, tmp_path: Path) -> None:
        sample = SampleProject("new")

        copy = sample.copy(tmp_path)

        assert self._files(copy) == ["BRIEF.md"]
        assert (copy / "BRIEF.md").read_text(encoding="utf-8") == sample.brief()

    @pytest.mark.parametrize("name", ["new", "existing"])
    def test_a_copy_is_a_clean_repository_of_one_commit(self, name: str, tmp_path: Path) -> None:
        copy = SampleProject(name).copy(tmp_path / name)

        commits = self._git(copy, "log", "--oneline").splitlines()

        assert [commit.split(" ", 1)[1] for commit in commits] == [f"Sample {name}"]
        assert self._git(copy, "status", "--porcelain") == ""

    @pytest.mark.parametrize("name", ["new", "existing"])
    def test_copying_into_a_folder_that_is_not_empty_is_refused(self, name: str, tmp_path: Path) -> None:
        (tmp_path / "notes.md").write_text("Kept.\n", encoding="utf-8")

        with pytest.raises(ValueError):  # noqa: PT011
            SampleProject(name).copy(tmp_path)

    @pytest.mark.parametrize("name", ["new", "existing"])
    def test_each_seeded_ambiguity_has_an_id_a_known_kind_and_a_marker(self, name: str) -> None:
        items = self._seeded(name)

        assert isinstance(items, list)
        assert items
        for item in items:
            assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", item["id"])
            assert item["kind"] in self.KINDS
            assert item["marker"].strip()
        assert len({item["id"] for item in items}) == len(items)

    def test_the_two_samples_seed_every_kind_that_needs_the_whole_corpus(self) -> None:
        kinds = {item["kind"] for name in ("new", "existing") for item in self._seeded(name)}

        assert set(self.CORPUS_KINDS) <= kinds

    @pytest.mark.parametrize("name", ["new", "existing"])
    def test_every_marker_can_be_found_in_the_copied_sample(self, name: str, tmp_path: Path) -> None:
        copy = SampleProject(name).copy(tmp_path / name)
        texts = [(copy / path).read_text(encoding="utf-8").casefold() for path in self._files(copy)]

        missing = [
            item["marker"]
            for item in self._seeded(name)
            if not any(item["marker"].casefold() in text for text in texts)
        ]

        assert missing == []

    @pytest.mark.parametrize(
        ("name", "reason"),
        [("new", "No module named 'reading'"), ("existing", "monthly_total")],
    )
    def test_the_acceptance_tests_fail_on_the_bare_copy(self, name: str, reason: str, tmp_path: Path) -> None:
        sample = SampleProject(name)
        project = sample.copy(tmp_path / "project")
        stored = sorted(sample.acceptance().glob("*.py.txt"))
        target = tmp_path / "acceptance"
        target.mkdir()
        for path in sample.acceptance().iterdir():
            if path.is_file():
                (target / sample.stored_name(path.name)).write_bytes(path.read_bytes())

        result = self._pytest(project, target)

        assert stored
        assert result.returncode in (pytest.ExitCode.TESTS_FAILED, pytest.ExitCode.INTERRUPTED), result.stdout
        assert reason in result.stdout

    def test_the_tests_of_the_existing_project_pass_on_the_bare_copy(self, tmp_path: Path) -> None:
        project = SampleProject("existing").copy(tmp_path / "project")

        result = self._pytest(project, project / "test")

        assert result.returncode == pytest.ExitCode.OK, result.stdout
