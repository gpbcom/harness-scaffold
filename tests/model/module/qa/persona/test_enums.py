from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.persona.enums import PersonaKind, PersonaPriority, PersonaSkill, PersonaStatus


class TestEnums:
    def test_the_kinds_have_their_values(self) -> None:
        assert [kind.value for kind in PersonaKind] == ["direct", "indirect"]

    def test_the_priorities_have_their_values(self) -> None:
        assert [priority.value for priority in PersonaPriority] == ["pilot", "wave2", "later"]

    def test_the_skills_have_their_values(self) -> None:
        assert [skill.value for skill in PersonaSkill] == ["novice", "intermediate", "expert"]

    def test_the_statuses_have_their_values(self) -> None:
        assert [status.value for status in PersonaStatus] == ["draft", "approved", "retired"]

    @pytest.mark.parametrize(
        ("enum", "value"),
        [
            (PersonaKind, "direct"),
            (PersonaPriority, "wave2"),
            (PersonaSkill, "expert"),
            (PersonaStatus, "retired"),
        ],
    )
    def test_a_member_is_built_from_its_value(self, enum: type, value: str) -> None:
        assert enum(value) == value

    @pytest.mark.parametrize("enum", [PersonaKind, PersonaPriority, PersonaSkill, PersonaStatus])
    def test_an_unknown_value_is_refused(self, enum: type) -> None:
        with pytest.raises(ValueError, match="unknown"):
            enum("unknown")

    def test_a_member_equals_its_value_string(self) -> None:
        assert PersonaStatus.DRAFT == "draft"
