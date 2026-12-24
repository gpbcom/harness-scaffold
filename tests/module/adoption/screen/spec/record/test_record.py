from __future__ import annotations

# Standard library imports
import hashlib
import json
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.screen.draft.record.entry.entry import DraftEntry
from hscaffold.model.module.adoption.screen.draft.record.record import DraftRecord
from hscaffold.module.adoption.screen.spec.exception import SEDrawingRecordUnreadableError
from hscaffold.module.adoption.screen.spec.record.record import DraftRecordFile


class TestDraftRecordFile:
    FOLDER: ClassVar[str] = "docs/retro"
    TEMPLATE: ClassVar[str] = "## Layout\n\nThe écran template.\n"

    @staticmethod
    def _entry(interface: str, route: str) -> DraftEntry:
        return DraftEntry.model_validate(
            {
                "interface": interface,
                "route": route,
                "page": "docs/specs/screens/s-f1-01-orders.md",
                "digest": f"sha256:{'a' * 64}",
                "skeleton": False,
            }
        )

    def _record(self) -> DraftRecord:
        return DraftRecord(entries=[self._entry("admin", "/users"), self._entry("shop", "/orders")])

    def _file(self, root: Path) -> DraftRecordFile:
        return DraftRecordFile(root, self.FOLDER)

    def test_the_record_is_screen_drawing_json_in_the_retro_folder(self, tmp_path: Path) -> None:
        assert self._file(tmp_path).path == tmp_path / "docs" / "retro" / "screen-drawing.json"

    def test_a_missing_file_gives_an_empty_record(self, tmp_path: Path) -> None:
        assert self._file(tmp_path).read() == DraftRecord()

    def test_a_written_record_is_read_back(self, tmp_path: Path) -> None:
        assert self._file(tmp_path).write(self._record()) is True

        assert self._file(tmp_path).read() == self._record()

    def test_the_text_is_sorted_indented_json_with_the_entries_in_order(self, tmp_path: Path) -> None:
        unsorted = DraftRecord(entries=list(reversed(self._record().entries)))
        file = self._file(tmp_path)

        file.write(unsorted)

        expected = self._record().model_dump(mode="json", by_alias=True)
        assert file.path.read_bytes() == (json.dumps(expected, sort_keys=True, indent=2) + "\n").encode("utf-8")

    def test_writing_the_same_record_again_changes_nothing(self, tmp_path: Path) -> None:
        file = self._file(tmp_path)
        file.write(self._record())
        written = file.path.read_bytes()

        assert file.write(self._record()) is False
        assert file.path.read_bytes() == written

    @pytest.mark.parametrize(
        "content",
        [b"{unclosed", b'{"entries": "none"}', b"\xff\xfe\x00"],
        ids=["not-json", "not-valid", "not-utf-8"],
    )
    def test_a_corrupt_file_is_refused(self, tmp_path: Path, content: bytes) -> None:
        file = self._file(tmp_path)
        file.path.parent.mkdir(parents=True)
        file.path.write_bytes(content)

        with pytest.raises(SEDrawingRecordUnreadableError):
            file.read()

    def test_a_record_that_cannot_be_written_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "docs").write_text("a file, not a folder", encoding="utf-8")

        with pytest.raises(SEDrawingRecordUnreadableError):
            self._file(tmp_path).write(self._record())

    def test_the_digest_is_that_of_the_bytes_in_order_then_of_the_template(self, tmp_path: Path) -> None:
        contents: List[bytes] = [b"second\r\n", b"first\x00"]
        paths = [tmp_path / "b.py", tmp_path / "a.png"]
        for path, content in zip(paths, contents, strict=True):
            path.write_bytes(content)
        expected = hashlib.sha256(b"".join(contents) + self.TEMPLATE.encode("utf-8")).hexdigest()

        digest = self._file(tmp_path).digest(paths, self.TEMPLATE)

        assert digest == f"sha256:{expected}"
        assert self._file(tmp_path).digest(paths, self.TEMPLATE) == digest

    def test_the_digest_changes_with_the_bytes_of_a_path_or_the_template(self, tmp_path: Path) -> None:
        path = tmp_path / "orders.py"
        path.write_bytes(b"one")
        file = self._file(tmp_path)
        before = file.digest([path], self.TEMPLATE)

        other_template = file.digest([path], f"{self.TEMPLATE}More.\n")
        path.write_bytes(b"two")

        assert other_template != before
        assert file.digest([path], self.TEMPLATE) != before

    def test_a_missing_path_counts_as_no_bytes(self, tmp_path: Path) -> None:
        file = self._file(tmp_path)

        assert file.digest([tmp_path / "gone.py"], self.TEMPLATE) == file.digest([], self.TEMPLATE)
