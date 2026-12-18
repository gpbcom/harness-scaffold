from __future__ import annotations

import os
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.edit.exception import SEClarificationEditInvalidPage
from hscaffold.module.spec.clarification.edit.edit import SpecPageEdit
from hscaffold.module.spec.clarification.exception import SEClarificationEditRefused

SECRET = "SECRET-TEXT-OF-THE-PAGE"


def an_edit(page: str = "page.md", line: int = 2, before: str = "two", after: str = "TWO") -> ClarificationEdit:
    return ClarificationEdit(page=page, line=line, before=before, after=after)


def files_of(folder: Path) -> List[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))


class TestSpecPageEdit:
    @pytest.mark.parametrize(
        ("original", "expected"),
        [
            (b"one\ntwo\nthree\n", b"one\nTWO\nthree\n"),
            (b"one\r\ntwo\r\nthree\r\n", b"one\r\nTWO\r\nthree\r\n"),
            (b"one\ntwo", b"one\nTWO"),
            (b"one\r\ntwo", b"one\r\nTWO"),
            (b"one\ntwo\r\nthree\n", b"one\nTWO\r\nthree\n"),
        ],
    )
    def test_only_the_line_changes_and_every_other_byte_stays(
        self, tmp_path: Path, original: bytes, expected: bytes
    ) -> None:
        (tmp_path / "page.md").write_bytes(original)
        SpecPageEdit(tmp_path).apply(an_edit())
        assert (tmp_path / "page.md").read_bytes() == expected

    @pytest.mark.parametrize(
        ("original", "expected"),
        [
            (b"one\ntwo\nthree\n", b"one\nA\nB\nthree\n"),
            (b"one\r\ntwo\r\nthree\r\n", b"one\r\nA\r\nB\r\nthree\r\n"),
            (b"one\ntwo", b"one\nA\nB"),
        ],
    )
    def test_an_after_of_several_lines_uses_the_line_end_of_the_replaced_line(
        self, tmp_path: Path, original: bytes, expected: bytes
    ) -> None:
        (tmp_path / "page.md").write_bytes(original)
        SpecPageEdit(tmp_path).apply(an_edit(after="A\nB"))
        assert (tmp_path / "page.md").read_bytes() == expected

    def test_a_page_in_a_sub_folder_is_edited(self, tmp_path: Path) -> None:
        (tmp_path / "f").mkdir()
        (tmp_path / "f" / "page.md").write_bytes(b"one\ntwo\n")
        SpecPageEdit(tmp_path).apply(an_edit(page="f/page.md"))
        assert (tmp_path / "f" / "page.md").read_bytes() == b"one\nTWO\n"

    def test_non_ascii_text_is_kept(self, tmp_path: Path) -> None:
        (tmp_path / "page.md").write_bytes("é\nTrès\nà\n".encode())
        SpecPageEdit(tmp_path).apply(an_edit(before="Très", after="Plus"))
        assert (tmp_path / "page.md").read_bytes() == "é\nPlus\nà\n".encode()

    @pytest.mark.parametrize(
        ("content", "edit"),
        [
            (b"one\nother\nthree\n", an_edit()),
            (b"one\ntwo\n", an_edit(line=3, before="x")),
            (b"one\ntwo\n", an_edit(line=9)),
            (b"one\ntwo \nthree\n", an_edit()),
        ],
    )
    def test_a_line_that_no_longer_holds_before_is_refused_and_the_page_is_unchanged(
        self, tmp_path: Path, content: bytes, edit: ClarificationEdit
    ) -> None:
        (tmp_path / "page.md").write_bytes(content)
        with pytest.raises(SEClarificationEditRefused):
            SpecPageEdit(tmp_path).apply(edit)
        assert (tmp_path / "page.md").read_bytes() == content
        assert files_of(tmp_path) == ["page.md"]

    def test_a_line_past_the_end_is_refused_and_names_the_page_and_the_line(self, tmp_path: Path) -> None:
        (tmp_path / "page.md").write_bytes(f"one\n{SECRET}\n".encode())
        with pytest.raises(SEClarificationEditRefused) as raised:
            SpecPageEdit(tmp_path).apply(an_edit(line=9))
        assert "page.md" in raised.value.cause
        assert "9" in raised.value.cause
        assert SECRET not in raised.value.message

    def test_a_different_line_is_refused_without_quoting_the_page(self, tmp_path: Path) -> None:
        (tmp_path / "page.md").write_bytes(f"one\n{SECRET}\n".encode())
        with pytest.raises(SEClarificationEditRefused) as raised:
            SpecPageEdit(tmp_path).apply(an_edit())
        assert "page.md" in raised.value.cause
        assert "2" in raised.value.cause
        assert SECRET not in raised.value.message

    def test_a_missing_page_is_refused_and_names_the_page(self, tmp_path: Path) -> None:
        with pytest.raises(SEClarificationEditRefused) as raised:
            SpecPageEdit(tmp_path).apply(an_edit(page="missing.md"))
        assert "missing.md" in raised.value.cause
        assert files_of(tmp_path) == []

    def test_a_page_that_is_not_utf_8_is_refused_and_unchanged(self, tmp_path: Path) -> None:
        content = b"one\ntwo\xff\nthree\n"
        (tmp_path / "page.md").write_bytes(content)
        with pytest.raises(SEClarificationEditRefused):
            SpecPageEdit(tmp_path).apply(an_edit())
        assert (tmp_path / "page.md").read_bytes() == content
        assert files_of(tmp_path) == ["page.md"]

    def test_a_link_to_a_file_outside_the_folder_is_refused_and_the_target_is_unchanged(self, tmp_path: Path) -> None:
        folder = tmp_path / "specs"
        folder.mkdir()
        outside = tmp_path / "outside.md"
        outside.write_bytes(b"one\ntwo\n")
        try:
            os.symlink(outside, folder / "page.md")
        except (OSError, NotImplementedError):
            pytest.skip("Symbolic links cannot be made here.")
        with pytest.raises(SEClarificationEditRefused):
            SpecPageEdit(folder).apply(an_edit())
        assert outside.read_bytes() == b"one\ntwo\n"
        assert (folder / "page.md").is_symlink()
        assert files_of(folder) == ["page.md"]

    def test_a_page_outside_the_folder_by_its_path_is_refused_when_the_edit_is_built(self, tmp_path: Path) -> None:
        (tmp_path / "outside.md").write_bytes(b"one\ntwo\n")
        with pytest.raises(SEClarificationEditInvalidPage):
            an_edit(page="../outside.md")
        assert (tmp_path / "outside.md").read_bytes() == b"one\ntwo\n"

    def test_a_write_that_fails_is_refused_with_the_page_unchanged_and_no_temporary_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "specs"
        folder.mkdir()
        (folder / "page.md").write_bytes(b"one\ntwo\n")
        folder.chmod(0o500)
        try:
            if os.access(folder, os.W_OK):
                pytest.skip("The folder stays writable for this user.")
            with pytest.raises(SEClarificationEditRefused) as raised:
                SpecPageEdit(folder).apply(an_edit())
            assert raised.value.__cause__ is not None
        finally:
            folder.chmod(0o700)
        assert (folder / "page.md").read_bytes() == b"one\ntwo\n"
        assert files_of(folder) == ["page.md"]

    def test_lines_gives_the_removed_line_then_one_added_line_per_line_of_after(self, tmp_path: Path) -> None:
        assert SpecPageEdit(tmp_path).lines(an_edit(before="old", after="A\nB")) == ["- old", "+ A", "+ B"]

    def test_lines_gives_one_added_line_for_a_one_line_after(self, tmp_path: Path) -> None:
        assert SpecPageEdit(tmp_path).lines(an_edit(before="old", after="new")) == ["- old", "+ new"]

    def test_lines_reads_and_writes_no_file(self, tmp_path: Path) -> None:
        SpecPageEdit(tmp_path / "missing").lines(an_edit())
        assert files_of(tmp_path) == []
