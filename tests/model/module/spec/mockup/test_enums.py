from __future__ import annotations

# Standard library imports
from enum import StrEnum

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.mockup.enums import MockupOutcome, MockupReportFormat


class TestEnums:
    def test_the_outcomes_have_their_values_in_order(self) -> None:
        assert [outcome.name for outcome in MockupOutcome] == ["FAILED", "KEPT", "SKELETON", "WRITTEN"]
        assert [outcome.value for outcome in MockupOutcome] == ["failed", "kept", "skeleton", "written"]

    def test_the_report_formats_have_their_values_in_order(self) -> None:
        assert [fmt.name for fmt in MockupReportFormat] == ["JSON", "TEXT"]
        assert [fmt.value for fmt in MockupReportFormat] == ["json", "text"]

    @pytest.mark.parametrize("enum", [MockupOutcome, MockupReportFormat])
    def test_each_enum_is_a_str_enum(self, enum: type) -> None:
        assert issubclass(enum, StrEnum)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert MockupOutcome("kept") is MockupOutcome.KEPT
        assert MockupReportFormat("json") is MockupReportFormat.JSON
        assert MockupOutcome.WRITTEN == "written"

    def test_an_unknown_outcome_is_refused(self) -> None:
        with pytest.raises(ValueError, match="lost"):
            MockupOutcome("lost")

    def test_an_unknown_report_format_is_refused(self) -> None:
        with pytest.raises(ValueError, match="xml"):
            MockupReportFormat("xml")
