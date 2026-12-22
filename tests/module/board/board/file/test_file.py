from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.exception import SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable
from hscaffold.module.board.board.file.file import BoardFile


def a_register() -> BoardRegister:
    record = BoardRecord(
        roadmap_id="T6.01",
        kind=BoardItemKind.TICKET,
        title="Caf\u00e9 board",
        tool_id="42",
        url="https://example.test/issues/42",
        parent="E6.1",
        blocked_by=["T5.01"],
        milestone="P6",
    )
    return BoardRegister(url="https://example.test/project/1", items=[record])


EXPECTED_TEXT: str = (
    "{\n"
    '  "url": "https://example.test/project/1",\n'
    '  "items": [\n'
    "    {\n"
    '      "roadmap-id": "T6.01",\n'
    '      "kind": "ticket",\n'
    '      "title": "Caf\u00e9 board",\n'
    '      "tool-id": "42",\n'
    '      "url": "https://example.test/issues/42",\n'
    '      "parent": "E6.1",\n'
    '      "blocked-by": [\n'
    '        "T5.01"\n'
    "      ],\n"
    '      "milestone": "P6"\n'
    "    }\n"
    "  ]\n"
    "}\n"
)


class TestBoardFile:
    def test_a_missing_file_reads_as_an_empty_register(self, tmp_path: Path) -> None:
        assert BoardFile(tmp_path).read() == BoardRegister()

    def test_the_path_is_the_board_file_under_the_root(self, tmp_path: Path) -> None:
        assert BoardFile(tmp_path).path() == tmp_path / ".hscaffold" / "board.json"

    def test_a_write_then_a_read_give_back_an_equal_register(self, tmp_path: Path) -> None:
        board_file = BoardFile(tmp_path)
        board_file.write(a_register())
        assert BoardFile(tmp_path).read() == a_register()

    def test_the_bytes_written_are_the_pinned_json_text(self, tmp_path: Path) -> None:
        board_file = BoardFile(tmp_path)
        board_file.write(a_register())
        data = board_file.path().read_bytes()
        assert data == EXPECTED_TEXT.encode("utf-8")
        assert b"\r" not in data
        assert data.endswith(b"}\n")

    def test_the_parent_folder_is_created(self, tmp_path: Path) -> None:
        BoardFile(tmp_path).write(BoardRegister())
        assert (tmp_path / ".hscaffold").is_dir()

    def test_an_empty_register_is_written_with_its_keys(self, tmp_path: Path) -> None:
        board_file = BoardFile(tmp_path)
        board_file.write(BoardRegister())
        assert board_file.path().read_bytes() == b'{\n  "url": null,\n  "items": []\n}\n'

    @pytest.mark.parametrize(
        "text",
        [
            "this is not json",
            "",
            '{"url": null, "items": [], "surprise": 1}',
            '{"url": null, "items": [{"roadmap-id": "T1.01", "kind": "ticket", "title": "A", "extra": 1}]}',
            "[1, 2]",
        ],
    )
    def test_a_file_that_is_not_a_valid_register_is_refused(self, tmp_path: Path, text: str) -> None:
        board_file = BoardFile(tmp_path)
        board_file.path().parent.mkdir()
        board_file.path().write_text(text, encoding="utf-8")
        with pytest.raises(SEBoardCreationFileInvalid) as raised:
            board_file.read()
        assert "board.json" in raised.value.cause

    def test_the_refusal_never_quotes_the_content(self, tmp_path: Path) -> None:
        board_file = BoardFile(tmp_path)
        board_file.path().parent.mkdir()
        board_file.path().write_text("topsecretvalue", encoding="utf-8")
        with pytest.raises(SEBoardCreationFileInvalid) as raised:
            board_file.read()
        assert "topsecretvalue" not in raised.value.cause

    def test_a_write_where_the_folder_is_a_plain_file_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / ".hscaffold").write_text("not a folder", encoding="utf-8")
        with pytest.raises(SEBoardCreationFileUnwritable) as raised:
            BoardFile(tmp_path).write(a_register())
        assert "board.json" in raised.value.cause
