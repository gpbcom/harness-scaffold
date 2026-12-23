from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.module.spec.clarification.edit.edit import SpecPageEdit
from hscaffold.module.spec.clarification.exception import SEClarificationEditRefused


class TestApplyAll:
    SECRET = "SECRET-TEXT-OF-THE-PAGE"
    FIRST = b"one\ntwo\nthree\n"
    SECOND = b"alpha\r\nbeta\r\n"

    def _pages(self, folder: Path) -> Path:
        (folder / "f").mkdir(exist_ok=True)
        (folder / "first.md").write_bytes(self.FIRST)
        (folder / "f" / "second.md").write_bytes(self.SECOND)
        return folder

    def _files(self, folder: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }

    def _edit(self, page: str, line: int, before: str, after: str) -> ClarificationEdit:
        return ClarificationEdit(page=page, line=line, before=before, after=after)

    def _valid(self) -> List[ClarificationEdit]:
        return [
            self._edit("first.md", 1, "one", "ONE"),
            self._edit("f/second.md", 2, "beta", "BETA"),
            self._edit("first.md", 3, "three", "THREE"),
        ]

    def test_several_edits_on_two_pages_are_all_written(self, tmp_path: Path) -> None:
        folder = self._pages(tmp_path)
        SpecPageEdit(folder).apply_all(self._valid())
        assert self._files(folder) == {
            "first.md": b"ONE\ntwo\nTHREE\n",
            "f/second.md": b"alpha\r\nBETA\r\n",
        }

    def test_a_longer_after_does_not_move_the_line_of_another_edit_of_the_page(self, tmp_path: Path) -> None:
        folder = self._pages(tmp_path)
        SpecPageEdit(folder).apply_all(
            [self._edit("first.md", 1, "one", "A\nB"), self._edit("first.md", 3, "three", "THREE")]
        )
        assert (folder / "first.md").read_bytes() == b"A\nB\ntwo\nTHREE\n"

    @pytest.mark.parametrize("position", [0, 3], ids=["refused first", "refused last"])
    @pytest.mark.parametrize(
        ("page", "line", "before"),
        [
            ("first.md", 2, SECRET),
            ("first.md", 9, "two"),
            ("missing.md", 1, "one"),
            ("broken.md", 1, "one"),
        ],
        ids=["changed line", "no such line", "missing page", "not utf-8"],
    )
    def test_one_edit_that_cannot_be_applied_leaves_every_page_as_it_was(
        self, tmp_path: Path, position: int, page: str, line: int, before: str
    ) -> None:
        folder = self._pages(tmp_path)
        (folder / "broken.md").write_bytes(b"one\xff\n")
        held = self._files(folder)
        edits = self._valid()
        edits.insert(position, self._edit(page, line, before, "NEW"))
        with pytest.raises(SEClarificationEditRefused) as raised:
            SpecPageEdit(folder).apply_all(edits)
        assert page in raised.value.cause
        assert self.SECRET not in raised.value.message
        assert self._files(folder) == held

    def test_a_page_outside_the_folder_through_a_link_leaves_every_page_as_it_was(self, tmp_path: Path) -> None:
        folder = tmp_path / "specs"
        folder.mkdir()
        self._pages(folder)
        outside = tmp_path / "outside.md"
        outside.write_bytes(b"one\n")
        try:
            os.symlink(outside, folder / "link.md")
        except (OSError, NotImplementedError):
            pytest.skip("Symbolic links cannot be made here.")
        held = self._files(folder)
        with pytest.raises(SEClarificationEditRefused):
            SpecPageEdit(folder).apply_all([*self._valid(), self._edit("link.md", 1, "one", "ONE")])
        assert self._files(folder) == held
        assert outside.read_bytes() == b"one\n"

    @pytest.mark.parametrize("after", ["TWO", "Two"], ids=["the same edit", "another text"])
    def test_two_edits_on_the_same_page_and_line_are_refused(self, tmp_path: Path, after: str) -> None:
        folder = self._pages(tmp_path)
        held = self._files(folder)
        edits = [
            self._edit("f/second.md", 1, "alpha", "ALPHA"),
            self._edit("first.md", 2, "two", "TWO"),
            self._edit("first.md", 2, "two", after),
        ]
        with pytest.raises(SEClarificationEditRefused):
            SpecPageEdit(folder).apply_all(edits)
        assert self._files(folder) == held

    @pytest.mark.parametrize("locked", ["a", "b"])
    def test_a_page_already_written_is_restored_when_a_later_write_fails(self, tmp_path: Path, locked: str) -> None:
        for name in ("a", "b"):
            (tmp_path / name).mkdir()
            (tmp_path / name / "page.md").write_bytes(self.FIRST)
        held = self._files(tmp_path)
        edits = [self._edit("a/page.md", 1, "one", "ONE"), self._edit("b/page.md", 1, "one", "ONE")]
        (tmp_path / locked).chmod(0o500)
        try:
            if os.access(tmp_path / locked, os.W_OK):
                pytest.skip("The folder stays writable for this user.")
            with pytest.raises(SEClarificationEditRefused):
                SpecPageEdit(tmp_path).apply_all(edits)
        finally:
            (tmp_path / locked).chmod(0o700)
        assert self._files(tmp_path) == held

    def test_an_empty_sequence_writes_nothing(self, tmp_path: Path) -> None:
        folder = self._pages(tmp_path)
        held = self._files(folder)
        SpecPageEdit(folder).apply_all([])
        assert self._files(folder) == held

    @pytest.mark.parametrize(
        ("original", "after"),
        [
            (b"one\ntwo\nthree\n", "TWO"),
            (b"one\r\ntwo\r\nthree\r\n", "A\nB"),
            (b"one\ntwo", "TWO"),
        ],
    )
    def test_one_edit_is_written_as_apply_writes_it(self, tmp_path: Path, original: bytes, after: str) -> None:
        edit = self._edit("page.md", 2, "two", after)
        (tmp_path / "all").mkdir()
        (tmp_path / "one").mkdir()
        (tmp_path / "all" / "page.md").write_bytes(original)
        (tmp_path / "one" / "page.md").write_bytes(original)
        SpecPageEdit(tmp_path / "all").apply_all([edit])
        SpecPageEdit(tmp_path / "one").apply(edit)
        assert self._files(tmp_path / "all") == self._files(tmp_path / "one")

    def test_one_edit_of_a_changed_line_is_refused_as_apply_refuses_it(self, tmp_path: Path) -> None:
        folder = self._pages(tmp_path)
        held = self._files(folder)
        with pytest.raises(SEClarificationEditRefused):
            SpecPageEdit(folder).apply_all([self._edit("first.md", 2, "other", "TWO")])
        assert self._files(folder) == held
