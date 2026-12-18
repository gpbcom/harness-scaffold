from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.retro.report.enums import RetroRole


class TestEnums:
    def test_the_roles_have_their_values(self) -> None:
        assert RetroRole.REVIEWER.value == "reviewer"
        assert RetroRole.WRITER.value == "writer"

    def test_the_enum_has_exactly_its_pinned_members(self) -> None:
        assert [role.value for role in RetroRole] == ["reviewer", "writer"]

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [role.value for role in RetroRole]

        assert len(set(values)) == len(values)
        assert len(RetroRole.__members__) == len(values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert RetroRole("writer") is RetroRole.WRITER

    def test_a_member_equals_its_value_string(self) -> None:
        assert RetroRole.REVIEWER == "reviewer"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="editor"):
            RetroRole("editor")
