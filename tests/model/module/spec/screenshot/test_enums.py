from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome, ScreenshotReportFormat


class TestEnums:
    def test_the_outcomes_have_their_values_in_order(self) -> None:
        assert [outcome.name for outcome in ScreenshotOutcome] == ["FAILED", "KEPT", "NOT_CAPTURED", "WRITTEN"]
        assert [outcome.value for outcome in ScreenshotOutcome] == ["failed", "kept", "not-captured", "written"]

    def test_the_report_formats_have_their_values_in_order(self) -> None:
        assert [fmt.name for fmt in ScreenshotReportFormat] == ["JSON", "TEXT"]
        assert [fmt.value for fmt in ScreenshotReportFormat] == ["json", "text"]

    @pytest.mark.parametrize("enum", [ScreenshotOutcome, ScreenshotReportFormat])
    def test_each_enum_is_a_str_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)

    @pytest.mark.parametrize("enum", [ScreenshotOutcome, ScreenshotReportFormat])
    def test_no_value_holds_an_underscore(self, enum: Type[StrEnum]) -> None:
        assert all("_" not in member.value for member in enum)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert ScreenshotOutcome("not-captured") is ScreenshotOutcome.NOT_CAPTURED
        assert ScreenshotReportFormat("json") is ScreenshotReportFormat.JSON

    def test_an_unknown_outcome_is_refused(self) -> None:
        with pytest.raises(ValueError, match="lost"):
            ScreenshotOutcome("lost")

    def test_an_unknown_report_format_is_refused(self) -> None:
        with pytest.raises(ValueError, match="xml"):
            ScreenshotReportFormat("xml")
