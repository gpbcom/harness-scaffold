from __future__ import annotations

import importlib.metadata
import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind


class TestFrozenBinary:
    WINDOWS_VARIABLES = ("USERPROFILE", "SYSTEMROOT", "TEMP", "TMP")

    @pytest.fixture
    def build(self, tmp_path: Path) -> Path:
        configured = os.environ.get("HSCAFFOLD_FROZEN_BUILD")
        if not configured:
            pytest.skip("HSCAFFOLD_FROZEN_BUILD is unset: the frozen build is tested in the freeze job only.")
        root = Path(__file__).resolve().parents[3]
        source = (root / configured).resolve()
        copy = tmp_path / "build"
        shutil.copytree(source, copy)
        return copy

    @pytest.fixture
    def work(self, tmp_path: Path) -> Path:
        folder = tmp_path / "work"
        folder.mkdir()
        return folder

    def _environment(self, build: Path) -> Dict[str, str]:
        environment = {"PATH": str(build), "NO_COLOR": "1", "TERM": "dumb", "COLUMNS": "120"}
        names = ["HOME"]
        if sys.platform == "win32":
            names.extend(self.WINDOWS_VARIABLES)
        for name in names:
            if name in os.environ:
                environment[name] = os.environ[name]
        return environment

    def _executable(self, name: str) -> str:
        return f"{name}.exe" if sys.platform == "win32" else name

    def _run(self, build: Path, name: str, arguments: List[str], folder: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [str(build / self._executable(name)), *arguments],
            cwd=folder,
            env=self._environment(build),
            capture_output=True,
            timeout=60,
        )

    def _text(self, data: bytes) -> str:
        return data.decode("utf-8", errors="replace").replace("\r\n", "\n")

    def _listing(self, build: Path, folder: Path) -> Dict[str, List[str]]:
        result = self._run(build, "hscaffold-registry-listing", [], folder)
        assert result.returncode == 0
        return json.loads(self._text(result.stdout))

    def test_no_python_is_on_the_path_of_the_run(self, build: Path) -> None:
        path = self._environment(build)["PATH"]
        assert shutil.which("python", path=path) is None
        assert shutil.which("python3", path=path) is None

    def test_version_prints_the_name_and_the_version_only(self, build: Path, work: Path) -> None:
        result = self._run(build, "hscaffold", ["--version"], work)
        expected = f"hscaffold {importlib.metadata.version('harness-scaffold')}\n"
        assert result.returncode == 0
        assert self._text(result.stdout) == expected
        assert result.stderr == b""

    def test_version_twice_gives_the_same_result_and_touches_no_file(self, build: Path, work: Path) -> None:
        first = self._run(build, "hscaffold", ["--version"], work)
        second = self._run(build, "hscaffold", ["--version"], work)
        assert (first.returncode, first.stdout, first.stderr) == (second.returncode, second.stdout, second.stderr)
        assert list(work.iterdir()) == []

    def test_help_prints_the_usage(self, build: Path, work: Path) -> None:
        result = self._run(build, "hscaffold", ["--help"], work)
        assert result.returncode == 0
        assert "Usage:" in self._text(result.stdout)

    def test_the_frozen_registry_matches_the_python_registry(self, build: Path, work: Path) -> None:
        registry = Registry()
        expected = {kind.value: registry.names(kind) for kind in registry.kinds()}
        assert self._listing(build, work) == expected

    @pytest.mark.parametrize("kind", list(RegistryKind), ids=lambda kind: kind.value)
    def test_the_frozen_registry_matches_the_entry_points_of_pyproject(
        self, kind: RegistryKind, build: Path, work: Path
    ) -> None:
        root = Path(__file__).resolve().parents[3]
        with open(root / "pyproject.toml", "rb") as handle:
            declared = tomllib.load(handle)
        table = declared.get("project", {}).get("entry-points", {}).get(kind.group, {})
        assert self._listing(build, work)[kind.value] == sorted(table)

    def test_the_listing_leaves_the_working_folder_empty(self, build: Path, work: Path) -> None:
        self._listing(build, work)
        assert list(work.iterdir()) == []
