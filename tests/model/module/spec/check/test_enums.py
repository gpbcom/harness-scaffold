from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName, SpecReportFormat


class TestEnums:
    def test_the_checks_have_their_values(self) -> None:
        assert SpecCheckName.FLOWCHARTS.value == "flowcharts"
        assert SpecCheckName.IDS.value == "ids"
        assert SpecCheckName.LINKS.value == "links"
        assert SpecCheckName.NAVIGATION.value == "navigation"
        assert SpecCheckName.RELEASES.value == "releases"
        assert SpecCheckName.SECTIONS.value == "sections"

    def test_the_enum_has_exactly_its_pinned_members(self) -> None:
        assert [name.value for name in SpecCheckName] == [
            "flowcharts",
            "ids",
            "links",
            "navigation",
            "releases",
            "sections",
        ]

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [name.value for name in SpecCheckName]

        assert len(set(values)) == len(values)
        assert len(SpecCheckName.__members__) == len(values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert SpecCheckName("links") is SpecCheckName.LINKS

    def test_a_member_equals_its_value_string(self) -> None:
        assert SpecCheckName.IDS == "ids"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="images"):
            SpecCheckName("images")

    def test_the_report_formats_have_their_values_in_order(self) -> None:
        assert [name.value for name in SpecReportFormat] == ["json", "text"]
        assert SpecReportFormat.JSON.value == "json"
        assert SpecReportFormat.TEXT.value == "text"

    def test_a_report_format_is_built_from_its_value(self) -> None:
        assert SpecReportFormat("text") is SpecReportFormat.TEXT
        assert SpecReportFormat.JSON == "json"

    def test_an_unknown_report_format_is_refused(self) -> None:
        with pytest.raises(ValueError, match="xml"):
            SpecReportFormat("xml")
