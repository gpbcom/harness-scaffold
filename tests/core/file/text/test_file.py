from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile

BOM = "\ufeff"


class TestTextFile:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("a\r\nb", "a\nb"),
            ("a\rb", "a\nb"),
            ("a\nb", "a\nb"),
            ("a\r\n\rb\n", "a\n\nb\n"),
            (BOM + "a", "a"),
            (BOM + BOM + "a", BOM + "a"),
            ("a" + BOM, "a" + BOM),
            ("  a  \n\n", "  a  \n\n"),
            ("a", "a"),
            ("", ""),
        ],
    )
    def test_normalise_changes_only_line_ends_and_one_leading_bom(self, text: str, expected: str) -> None:
        assert TextFile().normalise(text) == expected

    def test_write_gives_exactly_the_normalised_text_as_utf_8_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "a.txt"
        text = BOM + "one\r\ntwo\rthree\n"
        TextFile().write(path, text)
        assert path.read_bytes() == TextFile().normalise(text).encode()
        assert path.read_bytes() == b"one\ntwo\nthree\n"

    def test_write_adds_no_carriage_return_and_no_byte_order_mark(self, tmp_path: Path) -> None:
        path = tmp_path / "a.txt"
        TextFile().write(path, BOM + "a\r\nb\r\n")
        data = path.read_bytes()
        assert b"\r" not in data
        assert not data.startswith(b"\xef\xbb\xbf")

    def test_write_keeps_non_ascii_text(self, tmp_path: Path) -> None:
        path = tmp_path / "a.txt"
        TextFile().write(path, "é ✓")
        assert path.read_bytes() == "é ✓".encode()

    def test_write_creates_the_missing_parent_folders(self, tmp_path: Path) -> None:
        path = tmp_path / "x" / "y" / "a.txt"
        TextFile().write(path, "a")
        assert path.read_bytes() == b"a"

    def test_write_to_an_existing_folder_is_refused_naming_the_path(self, tmp_path: Path) -> None:
        with pytest.raises(SETextFileUnwritable) as raised:
            TextFile().write(tmp_path, "a")
        assert str(tmp_path) in raised.value.cause

    def test_writing_the_same_text_twice_gives_identical_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "a.txt"
        TextFile().write(path, "é\r\n✓")
        first = path.read_bytes()
        TextFile().write(path, "é\r\n✓")
        assert path.read_bytes() == first

    @pytest.mark.parametrize(
        "raw", [b"one\r\ntwo\r\n", b"one\rtwo\r", b"\xef\xbb\xbfone\ntwo\n", b"\xef\xbb\xbfone\r\ntwo\r\n"]
    )
    def test_read_returns_the_normalised_text(self, tmp_path: Path, raw: bytes) -> None:
        path = tmp_path / "a.txt"
        path.write_bytes(raw)
        assert TextFile().read(path) == "one\ntwo\n"

    def test_read_gives_back_what_write_wrote(self, tmp_path: Path) -> None:
        path = tmp_path / "a.txt"
        TextFile().write(path, "é\n✓")
        assert TextFile().read(path) == "é\n✓"

    def test_read_of_a_missing_file_is_refused_naming_the_path(self, tmp_path: Path) -> None:
        path = tmp_path / "missing.txt"
        with pytest.raises(SETextFileUnreadable) as raised:
            TextFile().read(path)
        assert str(path) in raised.value.cause

    def test_read_of_a_folder_is_refused_naming_the_path(self, tmp_path: Path) -> None:
        with pytest.raises(SETextFileUnreadable) as raised:
            TextFile().read(tmp_path)
        assert str(tmp_path) in raised.value.cause

    def test_read_of_invalid_utf_8_is_refused_naming_the_path(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.txt"
        path.write_bytes(b"\xff\xfe\x00bad")
        with pytest.raises(SETextFileUnreadable) as raised:
            TextFile().read(path)
        assert str(path) in raised.value.cause
