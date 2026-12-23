from __future__ import annotations

import os
from pathlib import Path

import pytest

from hscaffold.module.qa.report.exception import SEReportUnwritable
from hscaffold.module.qa.report.file.file import RunReportFile


class TestRunReportFile:
    def test_the_file_is_named_report_md(self) -> None:
        assert RunReportFile.FILE_NAME == "REPORT.md"

    def test_the_path_is_report_md_in_the_run_folder(self, tmp_path: Path) -> None:
        assert RunReportFile(tmp_path).path() == tmp_path / "REPORT.md"

    def test_write_returns_the_path_of_the_file(self, tmp_path: Path) -> None:
        assert RunReportFile(tmp_path).write("QA run") == tmp_path / "REPORT.md"

    def test_the_written_bytes_are_the_text_and_one_final_newline(self, tmp_path: Path) -> None:
        RunReportFile(tmp_path).write("QA run\nFull report: x")

        assert (tmp_path / "REPORT.md").read_bytes() == b"QA run\nFull report: x\n"

    def test_the_text_is_written_as_utf_8_with_lf_line_ends(self, tmp_path: Path) -> None:
        RunReportFile(tmp_path).write("Caf\u00e9\nsecond line")

        data = (tmp_path / "REPORT.md").read_bytes()
        assert data == "Caf\u00e9\nsecond line\n".encode("utf-8")
        assert b"\r" not in data

    def test_a_second_write_of_the_same_text_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        report = RunReportFile(tmp_path)
        report.write("QA run")
        path = report.path()
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))

        report.write("QA run")

        assert path.stat().st_mtime_ns == 1_000_000_000
        assert path.read_bytes() == b"QA run\n"

    def test_a_write_of_another_text_replaces_the_file(self, tmp_path: Path) -> None:
        report = RunReportFile(tmp_path)
        report.write("first")

        report.write("second")

        assert report.path().read_bytes() == b"second\n"

    def test_a_folder_that_is_a_file_raises_report_unwritable(self, tmp_path: Path) -> None:
        not_a_folder = tmp_path / "run"
        not_a_folder.write_text("in the way", encoding="utf-8")

        with pytest.raises(SEReportUnwritable):
            RunReportFile(not_a_folder).write("QA run")
