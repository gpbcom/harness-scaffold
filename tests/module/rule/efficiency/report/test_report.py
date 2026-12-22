from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.rule.efficiency.exception import SEEfficiencyReportMissingError
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile


class TestEfficiencyReportFile:
    def test_the_default_folder_and_the_file_name_are_pinned(self) -> None:
        assert EfficiencyReportFile.DIR_DEFAULT == ".harness/efficiency"
        assert EfficiencyReportFile.FILE_NAME == "EFFICIENCY-{phase}.md"

    def test_the_path_of_a_phase_is_under_the_default_folder(self, tmp_path: Path) -> None:
        report = EfficiencyReportFile(tmp_path)
        assert report.folder == ".harness/efficiency"
        assert report.path("P3") == tmp_path / ".harness" / "efficiency" / "EFFICIENCY-P3.md"

    def test_the_path_of_a_phase_is_under_a_given_folder(self, tmp_path: Path) -> None:
        report = EfficiencyReportFile(tmp_path, folder="docs/reports")
        assert report.path("P3") == tmp_path / "docs" / "reports" / "EFFICIENCY-P3.md"

    def test_a_written_report_is_read_back(self, tmp_path: Path) -> None:
        report = EfficiencyReportFile(tmp_path)
        written = report.write("P3", "# Report\n\nCafé\n")
        assert written == report.path("P3")
        assert report.exists("P3")
        assert report.read("P3") == "# Report\n\nCafé\n"

    def test_a_report_is_written_with_lf_line_ends(self, tmp_path: Path) -> None:
        report = EfficiencyReportFile(tmp_path)
        report.write("P3", "a\r\nb\r\n")
        assert b"\r" not in report.path("P3").read_bytes()

    def test_a_missing_report_is_refused_when_read(self, tmp_path: Path) -> None:
        report = EfficiencyReportFile(tmp_path)
        assert not report.exists("P3")
        with pytest.raises(SEEfficiencyReportMissingError):
            report.read("P3")

    def test_removing_a_report_deletes_it_and_is_safe_when_absent(self, tmp_path: Path) -> None:
        report = EfficiencyReportFile(tmp_path)
        report.write("P3", "text\n")
        report.remove("P3")
        assert not report.exists("P3")
        report.remove("P3")
        assert not report.exists("P3")
