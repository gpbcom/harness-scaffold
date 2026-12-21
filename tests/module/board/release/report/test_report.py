from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.board.release.enums import ReleaseOutcome
from hscaffold.model.module.board.release.suite.suite import SuiteResult
from hscaffold.module.board.release.exception import SEReleaseReportMissing
from hscaffold.module.board.release.report.report import ReleaseReports


class TestReleaseReports:
    def _write(self, folder: Path, suite: str, text: str) -> None:
        (folder / f"{suite}.xml").write_text(text, encoding="utf-8")

    def _results(self, *failed: int) -> List[SuiteResult]:
        return [SuiteResult(name=f"suite-{index}", passed=1, failed=count) for index, count in enumerate(failed)]

    def test_counts_are_read_from_a_testsuites_root(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            "python",
            '<testsuites><testsuite name="a" tests="10" failures="1" errors="2" skipped="3" time="1.5"/>'
            '<testsuite name="b" tests="4" failures="0" errors="0" skipped="1" time="2.0"/></testsuites>',
        )
        [result] = ReleaseReports().read(tmp_path, ["python"])
        assert result.name == "python"
        assert result.failed == 3
        assert result.skipped == 4
        assert result.passed == 14 - 3 - 4
        assert result.time_s == pytest.approx(3.5)

    def test_counts_are_read_from_a_testsuite_root(self, tmp_path: Path) -> None:
        self._write(tmp_path, "web", '<testsuite name="w" tests="5" failures="1" errors="0" skipped="0" time="0.25"/>')
        [result] = ReleaseReports().read(tmp_path, ["web"])
        assert (result.passed, result.failed, result.skipped) == (4, 1, 0)
        assert result.time_s == pytest.approx(0.25)

    def test_results_follow_the_order_of_the_suites(self, tmp_path: Path) -> None:
        self._write(tmp_path, "b", '<testsuite tests="1" failures="0" errors="0" skipped="0" time="1"/>')
        self._write(tmp_path, "a", '<testsuite tests="2" failures="0" errors="0" skipped="0" time="1"/>')
        results = ReleaseReports().read(tmp_path, ["b", "a"])
        assert [result.name for result in results] == ["b", "a"]

    def test_a_missing_file_raises_naming_the_suite(self, tmp_path: Path) -> None:
        with pytest.raises(SEReleaseReportMissing, match="python"):
            ReleaseReports().read(tmp_path, ["python"])

    def test_an_unreadable_file_raises_naming_the_suite(self, tmp_path: Path) -> None:
        self._write(tmp_path, "python", "<testsuite")
        with pytest.raises(SEReleaseReportMissing, match="python"):
            ReleaseReports().read(tmp_path, ["python"])

    @pytest.mark.parametrize(
        ("failed", "expected"),
        [
            ((0, 0), ReleaseOutcome.PASSED),
            ((0, 1), ReleaseOutcome.FAILED),
            ((2,), ReleaseOutcome.FAILED),
        ],
    )
    def test_the_verdict_passes_only_when_no_suite_failed(self, failed: tuple, expected: ReleaseOutcome) -> None:
        assert ReleaseReports().verdict(self._results(*failed)) == expected
