from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.ticket.report.exception import (
    SECarryReportInvalidBackupFolder,
    SECarryReportInvalidCarried,
    SECarryReportInvalidDurationMs,
    SECarryReportInvalidSkipped,
    SEInvalidCarryReportException,
)
from hscaffold.model.module.adoption.ticket.report.report import CarryReport


class TestCarryReport:
    def test_defaults(self) -> None:
        report = CarryReport()
        assert report.carried == []
        assert report.skipped == []
        assert report.backup_folder is None
        assert report.duration_ms == 0

    def test_full_valid_construction(self) -> None:
        report = CarryReport(
            carried=["T1.01", "T1.02"],
            skipped=["T1.03"],
            backup_folder="  .hscaffold/backups/2026-12-03T10-15-02Z  ",
            duration_ms=1200,
        )
        assert report.carried == ["T1.01", "T1.02"]
        assert report.skipped == ["T1.03"]
        assert report.backup_folder == ".hscaffold/backups/2026-12-03T10-15-02Z"
        assert report.duration_ms == 1200

    def test_none_becomes_the_default(self) -> None:
        report = CarryReport.model_validate(
            {"carried": None, "skipped": None, "backup_folder": None, "duration_ms": None}
        )
        assert report == CarryReport()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("carried", "T1.01", SECarryReportInvalidCarried),
            ("carried", [3], SECarryReportInvalidCarried),
            ("carried", [""], SECarryReportInvalidCarried),
            ("carried", ["   "], SECarryReportInvalidCarried),
            ("skipped", "T1.01", SECarryReportInvalidSkipped),
            ("skipped", [3], SECarryReportInvalidSkipped),
            ("skipped", [""], SECarryReportInvalidSkipped),
            ("skipped", ["   "], SECarryReportInvalidSkipped),
            ("backup_folder", "", SECarryReportInvalidBackupFolder),
            ("backup_folder", "   ", SECarryReportInvalidBackupFolder),
            ("backup_folder", 3, SECarryReportInvalidBackupFolder),
            ("backup_folder", True, SECarryReportInvalidBackupFolder),
            ("duration_ms", -1, SECarryReportInvalidDurationMs),
            ("duration_ms", True, SECarryReportInvalidDurationMs),
            ("duration_ms", False, SECarryReportInvalidDurationMs),
            ("duration_ms", 1.5, SECarryReportInvalidDurationMs),
            ("duration_ms", "soon", SECarryReportInvalidDurationMs),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as caught:
            CarryReport.model_validate({field: bad})
        assert isinstance(caught.value, SEInvalidCarryReportException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CarryReport.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        report = CarryReport(carried=["T1.01"], skipped=["T1.02"], backup_folder=".hscaffold/backups/a", duration_ms=5)
        assert CarryReport.model_validate(report.model_dump(mode="json")) == report

    def test_the_model_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidCarryReportException, SEInvalidModelException)
