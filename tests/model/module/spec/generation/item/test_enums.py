from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.generation.item.enums import GenerationPageKind


class TestEnums:
    def test_the_page_kinds_have_their_values(self) -> None:
        assert GenerationPageKind.DECISION.value == "d"
        assert GenerationPageKind.QUESTION.value == "q"

    def test_the_enum_has_exactly_its_pinned_members_in_order(self) -> None:
        assert [kind.value for kind in GenerationPageKind] == ["d", "q"]

    def test_the_values_are_unique(self) -> None:
        values = [kind.value for kind in GenerationPageKind]
        assert len(values) == len(set(values))

    def test_a_member_is_built_from_its_value(self) -> None:
        assert GenerationPageKind("q") is GenerationPageKind.QUESTION

    def test_a_member_equals_its_value_string(self) -> None:
        assert GenerationPageKind.DECISION == "d"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="x"):
            GenerationPageKind("x")
