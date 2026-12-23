from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer, ClarificationCheck, ClarificationMode


class TestEnums:
    def test_the_answers_have_their_values_in_order(self) -> None:
        assert [(a.name, a.value) for a in ClarificationAnswer] == [("KEEP", "keep"), ("SKIP", "skip")]

    def test_the_checks_have_their_values_in_order(self) -> None:
        assert [(c.name, c.value) for c in ClarificationCheck] == [
            ("CONTRADICTION", "contradiction"),
            ("DATA_MODEL", "data-model"),
            ("DRIFT", "drift"),
            ("DUPLICATE", "duplicate"),
            ("GLOSSARY", "glossary"),
            ("MEASURE", "measure"),
            ("USAGE", "usage"),
            ("WORDING", "wording"),
        ]

    @pytest.mark.parametrize(
        ("member", "value"),
        [("DUPLICATE", "duplicate"), ("USAGE", "usage")],
    )
    def test_the_check_of_a_duplicate_or_of_usage_has_its_value(self, member: str, value: str) -> None:
        assert ClarificationCheck[member] == value
        assert ClarificationCheck(value).name == member

    def test_the_checks_are_sorted_by_name(self) -> None:
        names = [member.name for member in ClarificationCheck]
        assert names == sorted(names)

    def test_the_modes_have_their_values_in_order(self) -> None:
        assert [(m.name, m.value) for m in ClarificationMode] == [("ASKED", "asked"), ("WARNING", "warning")]

    @pytest.mark.parametrize(
        ("enum", "value"),
        [(ClarificationAnswer, "keep"), (ClarificationCheck, "data-model"), (ClarificationMode, "warning")],
    )
    def test_a_member_is_built_from_its_value(self, enum: type, value: str) -> None:
        assert enum(value) == value

    @pytest.mark.parametrize("enum", [ClarificationAnswer, ClarificationCheck, ClarificationMode])
    def test_an_unknown_value_is_refused(self, enum: type) -> None:
        with pytest.raises(ValueError, match="nothing"):
            enum("nothing")

    def test_a_value_holds_no_underscore(self) -> None:
        for enum in (ClarificationAnswer, ClarificationCheck, ClarificationMode):
            assert all("_" not in member.value for member in enum)
