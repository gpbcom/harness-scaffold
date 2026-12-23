from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.ticket.verdict.page.page import VerdictPage
from hscaffold.module.ticket.verdict.exception import SEVerdictFileMissing, SEVerdictPageInvalid
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.verdict.verdict.helpers import a_file, a_written_file, sample_record

TOTAL = len(sample_record().checks)


class TestVerdictFilePage:
    def _names(self, pages: List[VerdictPage]) -> List[str]:
        return [check.name for page in pages for check in page.checks]

    def test_the_default_size_is_twenty_checks(self, tmp_path: Path) -> None:
        page = a_written_file(tmp_path).page()

        assert VerdictFile.PAGE_SIZE_ITEMS == 20
        assert (page.offset, page.size_items, page.total) == (0, 20, TOTAL)
        assert len(page.checks) == 20
        assert page.next_offset == 20

    @pytest.mark.parametrize("size", [1, 2, 5, 7, 20, TOTAL, TOTAL + 10])
    def test_every_check_is_read_exactly_once_across_the_pages(self, tmp_path: Path, size: int) -> None:
        pages = a_written_file(tmp_path).pages(size)

        assert self._names(pages) == [check.name for check in sample_record().checks]
        assert all(len(page.checks) <= size for page in pages)
        assert all(page.total == TOTAL for page in pages)

    @pytest.mark.parametrize("size", [1, 4, 7, 20])
    def test_the_next_offset_chains_the_pages(self, tmp_path: Path, size: int) -> None:
        file = a_written_file(tmp_path)
        offset: Optional[int] = 0
        read = 0

        while offset is not None:
            page = file.page(offset, size)
            assert page.offset == offset
            assert all(check.name for check in page.checks)
            read += len(page.checks)
            offset = page.next_offset

        assert read == TOTAL

    def test_the_last_page_has_no_next_offset(self, tmp_path: Path) -> None:
        pages = a_written_file(tmp_path).pages(10)

        assert [page.next_offset for page in pages] == [10, 20, None]

    def test_a_page_holds_whole_checks_with_their_failures(self, tmp_path: Path) -> None:
        page = a_written_file(tmp_path).page(1, 2)

        assert [check.name for check in page.checks] == ["python-lint", "python-typecheck"]
        assert [failure.file for failure in page.checks[0].failures] == [
            "src/pkg/a.py",
            "pyproject.toml",
            "src/pkg/b.py",
        ]

    @pytest.mark.parametrize("offset", [TOTAL, TOTAL + 1, 500])
    def test_an_offset_past_the_end_gives_an_empty_page(self, tmp_path: Path, offset: int) -> None:
        page = a_written_file(tmp_path).page(offset, 5)

        assert page.checks == []
        assert page.total == TOTAL
        assert page.next_offset is None

    @pytest.mark.parametrize(("offset", "size"), [(-1, 5), (-10, None), (0, 0), (0, -3), (3, 0)])
    def test_a_negative_offset_or_a_size_below_one_is_refused(
        self, tmp_path: Path, offset: int, size: Optional[int]
    ) -> None:
        file = a_written_file(tmp_path)

        with pytest.raises(SEVerdictPageInvalid):
            file.page(offset, size)

    def test_a_missing_file_cannot_be_paged(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictFileMissing):
            a_file(tmp_path).page()

    def test_the_same_file_gives_the_same_pages(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)

        assert file.pages(6) == file.pages(6)
