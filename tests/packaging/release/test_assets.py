from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import List, Optional

import pytest


class TestReleaseAssets:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "release" / "assets.py"
    VERSION = "1.2.3"
    NAMES = [
        "hscaffold-1.2.3-linux-x86_64.tar.gz",
        "hscaffold-1.2.3-macos-arm64.tar.gz",
        "hscaffold-1.2.3-windows-x86_64.zip",
        "harness_scaffold-1.2.3-py3-none-any.whl",
        "harness_scaffold-1.2.3.tar.gz",
        "SHA256SUMS",
    ]

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("assets", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _folder(self, tmp_path: Path, names: List[str]) -> Path:
        folder = tmp_path / "release"
        folder.mkdir()
        for name in names:
            (folder / name).write_bytes(b"")
        return folder

    def _attached(self, tmp_path: Path, names: List[str]) -> Path:
        attached = tmp_path / "attached.txt"
        attached.write_text("".join(f"{name}\n" for name in names), encoding="utf-8")
        return attached

    def _run(
        self, tmp_path: Path, version: Optional[str], folder: Optional[Path], attached: Optional[Path] = None
    ) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with the environment variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["GITHUB_STEP_SUMMARY"] = str(tmp_path / "summary.md")
        if version is not None:
            env["HSCAFFOLD_RELEASE_VERSION"] = version
        if folder is not None:
            env["HSCAFFOLD_RELEASE_FOLDER"] = str(folder)
        if attached is not None:
            env["HSCAFFOLD_ATTACHED"] = str(attached)
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    @pytest.mark.parametrize("version", ["1.2.3", "0.1.0.dev0"])
    def test_the_six_names_of_a_version_are_expected_in_order(self, version: str) -> None:
        assert self._module().ReleaseAssets(version).expected() == [
            f"hscaffold-{version}-linux-x86_64.tar.gz",
            f"hscaffold-{version}-macos-arm64.tar.gz",
            f"hscaffold-{version}-windows-x86_64.zip",
            f"harness_scaffold-{version}-py3-none-any.whl",
            f"harness_scaffold-{version}.tar.gz",
            "SHA256SUMS",
        ]

    @pytest.mark.parametrize("version", ["", "   "])
    def test_a_blank_version_is_refused(self, version: str) -> None:
        assets = self._module().ReleaseAssets(version)
        with pytest.raises(ValueError, match=r"The release version is blank\."):
            assets.expected()

    def test_the_missing_names_keep_the_expected_order(self) -> None:
        assets = self._module().ReleaseAssets(self.VERSION)
        present = [self.NAMES[4], self.NAMES[1]]
        assert assets.missing(present) == [self.NAMES[0], self.NAMES[2], self.NAMES[3], self.NAMES[5]]

    def test_nothing_is_missing_from_a_complete_list(self) -> None:
        assert self._module().ReleaseAssets(self.VERSION).missing(list(reversed(self.NAMES))) == []

    def test_other_versions_and_unknown_platforms_are_unexpected_and_sorted(self) -> None:
        strangers = [
            "hscaffold-1.2.3-linux-arm64.tar.gz",
            "hscaffold-1.2.2-linux-x86_64.tar.gz",
            "harness_scaffold-1.2.2-py3-none-any.whl",
        ]
        assets = self._module().ReleaseAssets(self.VERSION)
        assert assets.unexpected([*self.NAMES, *strangers, "notes.txt"]) == sorted(strangers)

    def test_only_the_regular_files_of_a_folder_are_named_and_sorted(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, ["b.txt", "a.txt"])
        (folder / "nested").mkdir()
        (folder / "nested" / "c.txt").write_bytes(b"")
        assert self._module().ReleaseAssets(self.VERSION).names(folder) == ["a.txt", "b.txt"]

    def test_the_names_of_a_missing_folder_are_refused(self, tmp_path: Path) -> None:
        assets = self._module().ReleaseAssets(self.VERSION)
        with pytest.raises(FileNotFoundError, match="does not exist"):
            assets.names(tmp_path / "absent")

    def test_a_complete_folder_passes_and_is_added_to_the_step_summary(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, self.NAMES)
        (tmp_path / "summary.md").write_text("Earlier line.\n", encoding="utf-8")
        result = self._run(tmp_path, self.VERSION, folder)
        sentence = "The release folder holds the 6 files of version 1.2.3.\n"
        assert result.returncode == 0
        assert result.stdout == sentence
        assert (tmp_path / "summary.md").read_text(encoding="utf-8") == "Earlier line.\n" + sentence

    def test_the_release_folder_is_checked_when_no_folder_is_given(self, tmp_path: Path) -> None:
        self._folder(tmp_path, self.NAMES)
        result = self._run(tmp_path, self.VERSION, None)
        assert result.returncode == 0
        assert result.stdout == "The release folder holds the 6 files of version 1.2.3.\n"

    def test_a_folder_without_the_windows_zip_is_refused(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, [name for name in self.NAMES if not name.endswith(".zip")])
        result = self._run(tmp_path, self.VERSION, folder)
        assert result.returncode == 1
        assert "Missing: hscaffold-1.2.3-windows-x86_64.zip\n" in result.stdout + result.stderr

    def test_a_folder_with_a_file_of_another_version_is_refused(self, tmp_path: Path) -> None:
        stranger = "hscaffold-1.2.2-linux-x86_64.tar.gz"
        folder = self._folder(tmp_path, [*self.NAMES, stranger])
        result = self._run(tmp_path, self.VERSION, folder)
        assert result.returncode == 1
        assert f"Not of version 1.2.3: {stranger}\n" in result.stdout + result.stderr

    def test_a_missing_folder_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "absent"
        result = self._run(tmp_path, self.VERSION, folder)
        assert result.returncode == 1
        assert f"The release folder {folder} does not exist.\n" in result.stdout + result.stderr

    def test_only_the_files_not_yet_attached_are_listed_in_order(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, self.NAMES)
        attached = self._attached(tmp_path, [self.NAMES[5], "", self.NAMES[0], "", self.NAMES[2]])
        result = self._run(tmp_path, self.VERSION, folder, attached)
        assert result.returncode == 0
        assert result.stdout == f"{self.NAMES[1]}\n{self.NAMES[3]}\n{self.NAMES[4]}\n"

    def test_nothing_is_listed_when_everything_is_attached(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, self.NAMES)
        attached = self._attached(tmp_path, self.NAMES)
        result = self._run(tmp_path, self.VERSION, folder, attached)
        assert result.returncode == 0
        assert result.stdout == ""

    def test_a_name_neither_attached_nor_in_the_folder_is_refused(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, self.NAMES[:-1])
        attached = self._attached(tmp_path, self.NAMES[:3])
        result = self._run(tmp_path, self.VERSION, folder, attached)
        assert result.returncode == 1
        assert "Missing: SHA256SUMS\n" in result.stdout + result.stderr

    def test_a_missing_list_of_attached_files_is_refused(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, self.NAMES)
        attached = tmp_path / "absent.txt"
        result = self._run(tmp_path, self.VERSION, folder, attached)
        assert result.returncode == 1
        assert f"The list of attached assets {attached} does not exist.\n" in result.stdout + result.stderr

    def test_an_unset_version_gives_2_and_its_sentence(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path, self.NAMES)
        result = self._run(tmp_path, None, folder)
        assert result.returncode == 2
        assert "HSCAFFOLD_RELEASE_VERSION is not set.\n" in result.stdout + result.stderr
