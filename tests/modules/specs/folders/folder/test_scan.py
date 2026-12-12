from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.specs.exceptions import SESpecFolderForeignFile
from hscaffold.modules.specs.folders.folder import SpecFolder


class TestFolderScan:
    FOLDER = "docs/specs"

    @staticmethod
    def write(root: Path, relative: str, text: str = "x\n") -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    @staticmethod
    def snapshot(root: Path) -> Dict[str, Optional[str]]:
        return {
            path.relative_to(root).as_posix(): (path.read_text(encoding="utf-8") if path.is_file() else None)
            for path in sorted(root.rglob("*"))
        }

    def scan(self, root: Path) -> SpecFolder:
        return SpecFolder(ScopeRoots(project=root, home=root / "home"), "0.0.0", folder=self.FOLDER)

    def test_an_absent_folder_holds_no_foreign_file(self, tmp_path: Path) -> None:
        assert self.scan(tmp_path).first_foreign([]) is None
        self.scan(tmp_path).check([])

    def test_an_empty_folder_holds_no_foreign_file(self, tmp_path: Path) -> None:
        (tmp_path / self.FOLDER).mkdir(parents=True)
        assert self.scan(tmp_path).first_foreign([]) is None
        self.scan(tmp_path).check([])

    @pytest.mark.parametrize("name", ["page.md", "PAGE.MD", "deep/er/page.md", "Mixed.Md"])
    def test_markdown_files_are_not_foreign(self, tmp_path: Path, name: str) -> None:
        self.write(tmp_path, f"{self.FOLDER}/{name}")
        assert self.scan(tmp_path).first_foreign([]) is None
        self.scan(tmp_path).check([])

    @pytest.mark.parametrize("name", ["notes.txt", "main.py", "deep/er/notes.txt", "noextension"])
    def test_a_non_markdown_file_is_returned_relative_to_the_root(self, tmp_path: Path, name: str) -> None:
        self.write(tmp_path, f"{self.FOLDER}/{name}")
        assert self.scan(tmp_path).first_foreign([]) == f"{self.FOLDER}/{name}"

    def test_the_first_foreign_file_in_path_order_is_returned(self, tmp_path: Path) -> None:
        self.write(tmp_path, f"{self.FOLDER}/z/notes.txt")
        self.write(tmp_path, f"{self.FOLDER}/a/main.py")
        self.write(tmp_path, f"{self.FOLDER}/page.md")
        assert self.scan(tmp_path).first_foreign([]) == f"{self.FOLDER}/a/main.py"

    def test_a_managed_non_markdown_file_is_not_foreign(self, tmp_path: Path) -> None:
        self.write(tmp_path, f"{self.FOLDER}/data/index.json")
        managed: List[str] = [f"{self.FOLDER}/data/index.json"]
        assert self.scan(tmp_path).first_foreign(managed) is None
        self.scan(tmp_path).check(managed)

    def test_only_unmanaged_files_are_returned(self, tmp_path: Path) -> None:
        self.write(tmp_path, f"{self.FOLDER}/a.json")
        self.write(tmp_path, f"{self.FOLDER}/b.txt")
        assert self.scan(tmp_path).first_foreign([f"{self.FOLDER}/a.json"]) == f"{self.FOLDER}/b.txt"

    def test_a_folder_path_that_is_a_file_is_itself_foreign(self, tmp_path: Path) -> None:
        self.write(tmp_path, self.FOLDER)
        assert self.scan(tmp_path).first_foreign([]) == self.FOLDER
        with pytest.raises(SESpecFolderForeignFile):
            self.scan(tmp_path).check([])

    def test_check_refuses_a_foreign_file_and_names_it(self, tmp_path: Path) -> None:
        self.write(tmp_path, f"{self.FOLDER}/sub/notes.txt")
        with pytest.raises(SESpecFolderForeignFile) as raised:
            self.scan(tmp_path).check([])
        assert f"{self.FOLDER}/sub/notes.txt" in raised.value.cause
        assert "--folder" in raised.value.action

    def test_the_scan_changes_and_creates_no_file(self, tmp_path: Path) -> None:
        self.write(tmp_path, f"{self.FOLDER}/page.md")
        self.write(tmp_path, f"{self.FOLDER}/notes.txt", "keep\n")
        before = self.snapshot(tmp_path)
        scan = self.scan(tmp_path)
        scan.first_foreign([])
        with pytest.raises(SESpecFolderForeignFile):
            scan.check([])
        assert self.snapshot(tmp_path) == before

    def test_the_scan_creates_nothing_for_an_absent_folder(self, tmp_path: Path) -> None:
        self.scan(tmp_path).check([])
        assert list(tmp_path.iterdir()) == []
