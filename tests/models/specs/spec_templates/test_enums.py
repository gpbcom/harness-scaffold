from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.specs.spec_templates.enums import SpecTemplateKind


class TestEnums:
    def test_the_kinds_have_their_values(self) -> None:
        assert SpecTemplateKind.PAGE.value == "page"
        assert SpecTemplateKind.README.value == "readme"

    def test_the_enum_has_exactly_its_pinned_members(self) -> None:
        assert [kind.value for kind in SpecTemplateKind] == ["page", "readme"]

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [kind.value for kind in SpecTemplateKind]

        assert len(set(values)) == len(values)
        assert len(SpecTemplateKind.__members__) == len(values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert SpecTemplateKind("readme") is SpecTemplateKind.README

    def test_a_member_equals_its_value_string(self) -> None:
        assert SpecTemplateKind.PAGE == "page"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="folder"):
            SpecTemplateKind("folder")
