from __future__ import annotations

import importlib.metadata
import importlib.util
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path
from typing import Dict, List

import pytest


class TestArchiveContent:
    ROOT = Path(__file__).resolve().parents[4]
    VARIABLE = "HSCAFFOLD_FROZEN_ARCHIVE"

    def _archive(self) -> Path:
        value = os.environ.get(self.VARIABLE)
        if not value:
            pytest.skip(f"{self.VARIABLE} is not set.")
        found = sorted(path for path in (self.ROOT / value).iterdir() if path.name.endswith((".zip", ".tar.gz")))
        assert len(found) == 1
        return found[0]

    def _unpacked(self, tmp_path: Path) -> Path:
        archive = self._archive()
        if archive.name.endswith(".zip"):
            with zipfile.ZipFile(archive) as opened:
                opened.extractall(tmp_path)
        else:
            with tarfile.TarFile.gzopen(archive) as opened:
                opened.extractall(tmp_path)
        tops = [path for path in tmp_path.iterdir() if path.is_dir()]
        assert len(tops) == 1
        assert tops[0].name.startswith("hscaffold-")
        return tops[0]

    def _program(self, top: Path) -> Path:
        return top / ("hscaffold.exe" if sys.platform == "win32" else "hscaffold")

    def _distributions(self) -> List[str]:
        spec = importlib.util.spec_from_file_location(
            "bundled_licences_under_test", self.ROOT / "packaging" / "freeze" / "bundled_licences.py"
        )
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.BundledLicences().distributions()

    def _environment(self, top: Path) -> Dict[str, str]:
        environment = {"PATH": str(top), "NO_COLOR": "1"}
        if sys.platform == "win32":
            for name in ("SYSTEMROOT", "TEMP", "TMP", "USERPROFILE"):
                environment[name] = os.environ.get(name, "")
        return environment

    def test_the_archive_holds_one_top_folder_with_the_program(self, tmp_path: Path) -> None:
        top = self._unpacked(tmp_path)

        assert self._program(top).is_file()

    def test_the_archive_holds_the_licence_of_the_repository(self, tmp_path: Path) -> None:
        top = self._unpacked(tmp_path)

        assert (top / "LICENSE").read_bytes() == (self.ROOT / "LICENSE").read_bytes()

    def test_the_archive_holds_the_licences_of_every_bundled_dependency(self, tmp_path: Path) -> None:
        top = self._unpacked(tmp_path)

        missing = [
            name
            for name in self._distributions()
            if not (top / "licences" / name).is_dir() or not any((top / "licences" / name).rglob("*"))
        ]

        assert missing == []

    def test_the_unpacked_program_prints_its_version_the_same_way_twice(self, tmp_path: Path) -> None:
        top = self._unpacked(tmp_path)
        assert shutil.which("python", path=str(top)) is None
        assert shutil.which("python3", path=str(top)) is None
        expected = f"hscaffold {importlib.metadata.version('harness-scaffold')}\n"

        runs = [
            subprocess.run(
                [str(self._program(top)), "--version"],
                env=self._environment(top),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            for _ in range(2)
        ]

        assert [run.returncode for run in runs] == [0, 0]
        assert [run.stdout for run in runs] == [expected, expected]
