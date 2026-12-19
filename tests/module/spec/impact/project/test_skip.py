from __future__ import annotations

import os
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.module.spec.impact.project.project import ProjectCitations
from hscaffold.module.spec.impact.search.search import IdSearch


class TestSkippedFiles:
    SPEC_ID = "BR-F4-01"

    def _write(self, root: Path, relative: str, data: bytes) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def _text(self) -> bytes:
        return f"cites {self.SPEC_ID}\n".encode()

    def _citations(self, root: Path, folder: str = "docs/specs") -> List[SpecCitation]:
        return ProjectCitations(root, folder, IdSearch([self.SPEC_ID])).of_project()

    def _paths(self, root: Path, folder: str = "docs/specs") -> List[str]:
        return sorted(c.path for c in self._citations(root, folder))

    @pytest.mark.parametrize("folder", ["docs/specs", "specifications", "a/b"])
    @pytest.mark.parametrize("name", ["page.md", "ids.md", "_templates/template.md", "01/deep/page.md"])
    def test_a_markdown_file_below_the_specifications_folder_is_never_read(
        self, tmp_path: Path, folder: str, name: str
    ) -> None:
        self._write(tmp_path, f"{folder}/{name}", self._text())
        self._write(tmp_path, "src/a.py", self._text())
        assert self._paths(tmp_path, folder) == ["src/a.py"]

    def test_a_markdown_file_outside_the_specifications_folder_is_read(self, tmp_path: Path) -> None:
        self._write(tmp_path, "docs/guide.md", self._text())
        assert self._paths(tmp_path) == ["docs/guide.md"]

    @pytest.mark.parametrize("folder", sorted(ProjectCitations.SKIPPED_FOLDERS))
    def test_a_file_below_a_skipped_folder_is_never_read(self, tmp_path: Path, folder: str) -> None:
        self._write(tmp_path, f"{folder}/a.py", self._text())
        self._write(tmp_path, f"src/pkg/{folder}/deep/b.py", self._text())
        self._write(tmp_path, "src/c.py", self._text())
        assert self._paths(tmp_path) == ["src/c.py"]

    @pytest.mark.parametrize("skipped", ProjectCitations.SKIPPED_PATHS)
    def test_a_file_below_a_skipped_path_is_never_read(self, tmp_path: Path, skipped: str) -> None:
        self._write(tmp_path, f"{skipped}/a.txt", self._text())
        self._write(tmp_path, "src/c.py", self._text())
        assert self._paths(tmp_path) == ["src/c.py"]

    @pytest.mark.parametrize("marker", ["folder", "file"])
    def test_a_checkout_of_its_own_is_never_read(self, tmp_path: Path, marker: str) -> None:
        self._write(tmp_path, "other/src/a.py", self._text())
        if marker == "folder":
            (tmp_path / "other" / ".git").mkdir()
        else:
            self._write(tmp_path, "other/.git", b"gitdir: ../elsewhere\n")
        self._write(tmp_path, "src/c.py", self._text())
        assert self._paths(tmp_path) == ["src/c.py"]

    def test_a_binary_file_holding_the_id_after_a_null_byte_is_never_read(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/a.bin", b"\x00" + self._text())
        self._write(tmp_path, "src/c.py", self._text())
        assert self._paths(tmp_path) == ["src/c.py"]

    def test_a_file_that_is_not_utf8_outside_the_tickets_is_never_read(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/a.txt", b"\xff\xfe " + self._text())
        self._write(tmp_path, "src/c.py", self._text())
        assert self._paths(tmp_path) == ["src/c.py"]

    def test_a_symbolic_link_to_a_file_is_never_read(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/real.py", self._text())
        try:
            os.symlink(tmp_path / "src" / "real.py", tmp_path / "src" / "link.py")
        except (OSError, NotImplementedError):
            pytest.skip("Symbolic links cannot be made here.")
        assert self._paths(tmp_path) == ["src/real.py"]
