from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.spec.exception import SESpecIdRecordUnreadable
from hscaffold.module.spec.page.id.id import SpecIdAllocator


class TestRecord:
    def test_a_missing_file_reads_as_an_empty_list(self, tmp_path: Path) -> None:
        assert SpecIdAllocator().recorded(tmp_path) == []

    def test_render_adds_the_header_and_the_id_and_writes_nothing(self, tmp_path: Path) -> None:
        text = SpecIdAllocator().record_with(tmp_path, SpecId(prefix="BR", owner="F4", number=8))
        assert text.startswith(SpecIdAllocator.RECORD_HEADER)
        assert text.rstrip("\n").endswith("- BR-F4-08")
        assert not (tmp_path / "ids.md").exists()

    def test_the_ids_read_back_in_file_order(self, tmp_path: Path) -> None:
        allocator = SpecIdAllocator()
        first = allocator.record_with(tmp_path, SpecId(prefix="BR", owner="F4", number=9))
        (tmp_path / "ids.md").write_text(first, encoding="utf-8")
        second = allocator.record_with(tmp_path, SpecId(prefix="BR", owner="F4", number=2))
        (tmp_path / "ids.md").write_text(second, encoding="utf-8")
        assert allocator.recorded(tmp_path) == ["BR-F4-09", "BR-F4-02"]
        assert second.startswith(SpecIdAllocator.RECORD_HEADER)
        assert second.count(SpecIdAllocator.RECORD_HEADER) == 1

    def test_read_of_a_file_that_is_not_utf8_is_unreadable(self, tmp_path: Path) -> None:
        (tmp_path / "ids.md").write_bytes(b"\xff\xfe\x00bad")
        with pytest.raises(SESpecIdRecordUnreadable):
            SpecIdAllocator().recorded(tmp_path)

    def test_render_of_a_file_that_is_not_utf8_is_unreadable(self, tmp_path: Path) -> None:
        (tmp_path / "ids.md").write_bytes(b"\xff\xfe\x00bad")
        with pytest.raises(SESpecIdRecordUnreadable):
            SpecIdAllocator().record_with(tmp_path, SpecId(prefix="BR", owner="F4", number=1))
