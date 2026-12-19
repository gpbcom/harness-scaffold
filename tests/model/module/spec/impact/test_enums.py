from __future__ import annotations

# Standard library imports
from enum import StrEnum

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.impact.enums import SpecCitationKind, SpecImpactFormat


class TestEnums:
    def test_the_citation_kinds_have_their_values_in_order(self) -> None:
        assert [kind.name for kind in SpecCitationKind] == ["FILE", "PAGE", "TASK", "TEST", "TICKET"]
        assert [kind.value for kind in SpecCitationKind] == ["file", "page", "task", "test", "ticket"]

    def test_the_impact_formats_have_their_values_in_order(self) -> None:
        assert [fmt.name for fmt in SpecImpactFormat] == ["JSON", "TEXT"]
        assert [fmt.value for fmt in SpecImpactFormat] == ["json", "text"]

    @pytest.mark.parametrize("enum", [SpecCitationKind, SpecImpactFormat])
    def test_each_enum_is_a_str_enum(self, enum: type) -> None:
        assert issubclass(enum, StrEnum)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert SpecCitationKind("task") is SpecCitationKind.TASK
        assert SpecImpactFormat("json") is SpecImpactFormat.JSON
        assert SpecCitationKind.PAGE == "page"

    def test_an_unknown_citation_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="image"):
            SpecCitationKind("image")

    def test_an_unknown_impact_format_is_refused(self) -> None:
        with pytest.raises(ValueError, match="xml"):
            SpecImpactFormat("xml")
