from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.module.ticket.verdict.exception import SEVerdictFileMissing, SEVerdictPageInvalid
from tests.module.ticket.verdict.verdict.helpers import EXTRA_CHECKS, a_file, a_written_file, sample_outputs

PASSING = ["merge", "typescript"]


class TestVerdictFileBlockers:
    def _by_check(self, blockers: List[FixBlocker], check: str) -> List[FixBlocker]:
        return [blocker for blocker in blockers if blocker.check == check]

    def test_every_failure_of_a_failing_check_becomes_one_blocker(self, tmp_path: Path) -> None:
        blockers = a_written_file(tmp_path).blockers()

        lint = self._by_check(blockers, "python-lint")

        assert [(blocker.source, blocker.file, blocker.line, blocker.text) for blocker in lint] == [
            ("python-lint", "src/pkg/a.py", 3, "E501 line too long"),
            ("python-lint", "pyproject.toml", None, "Missing the lint section"),
            ("python-lint", "src/pkg/b.py", 9, "F401 unused import"),
        ]

    def test_a_failing_check_with_no_failure_becomes_one_blocker_naming_its_output(self, tmp_path: Path) -> None:
        blockers = a_written_file(tmp_path).blockers()

        only = self._by_check(blockers, "python-test")

        assert len(only) == 1
        assert only[0].source == "python-test"
        assert only[0].file is None
        assert only[0].text == (f"The check python-test ended failed. See {sample_outputs()['python-test']}")

    def test_a_timed_out_check_becomes_one_blocker_saying_it_timed_out(self, tmp_path: Path) -> None:
        blockers = a_written_file(tmp_path).blockers()

        only = self._by_check(blockers, "build")

        assert len(only) == 1
        assert only[0].file is None
        assert only[0].text.startswith("The check build ended timed-out.")
        assert sample_outputs()["build"] in only[0].text

    @pytest.mark.parametrize("check", PASSING)
    def test_a_passed_or_skipped_check_gives_no_blocker(self, tmp_path: Path, check: str) -> None:
        assert self._by_check(a_written_file(tmp_path).blockers(), check) == []

    def test_the_blockers_count_every_failure_of_every_page(self, tmp_path: Path) -> None:
        blockers = a_written_file(tmp_path).blockers()

        assert len(blockers) == 3 + 2 + 1 + 1 + EXTRA_CHECKS

    @pytest.mark.parametrize("size", [1, 3, 20, 100])
    def test_the_page_size_does_not_change_the_blockers(self, tmp_path: Path, size: int) -> None:
        file = a_written_file(tmp_path)

        assert file.blockers(size) == file.blockers()

    def test_reading_twice_gives_the_same_blockers(self, tmp_path: Path) -> None:
        file = a_written_file(tmp_path)

        assert file.blockers() == file.blockers()

    def test_a_size_below_one_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictPageInvalid):
            a_written_file(tmp_path).blockers(0)

    def test_a_missing_file_gives_no_blockers_but_an_error(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictFileMissing):
            a_file(tmp_path).blockers()
