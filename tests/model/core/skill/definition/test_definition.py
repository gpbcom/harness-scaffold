from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.core.skill.definition.exception import (
    SESkillDefinitionInvalidBody,
    SESkillDefinitionInvalidDescription,
    SESkillDefinitionInvalidName,
    SESkillDefinitionInvalidSideEffects,
)

DESCRIPTION = "Plan a ticket of the roadmap. Use when a ticket must be planned."


def a_skill(**changes: JsonValue) -> SkillDefinition:
    data: Dict[str, JsonValue] = {
        "name": "ticket-plan",
        "description": DESCRIPTION,
        "body": "# Plan a ticket\n\nRead the roadmap.",
    }
    data.update(changes)
    return SkillDefinition.model_validate(data)


def a_description_of(length: int) -> str:
    start = "Plan a ticket. Use when "
    return start + "a" * (length - len(start) - 1) + "."


class TestSkillDefinition:
    def test_defaults(self) -> None:
        assert a_skill().side_effects is False

    def test_full_valid_construction(self) -> None:
        changes: Dict[str, JsonValue] = {
            "name": "  ticket-plan  ",
            "description": f"  {DESCRIPTION}  ",
            "side-effects": True,
        }
        skill = a_skill(**changes)
        assert skill.name == "ticket-plan"
        assert skill.description == DESCRIPTION
        assert skill.side_effects is True
        assert skill.body == "# Plan a ticket\n\nRead the roadmap."

    def test_none_becomes_the_default(self) -> None:
        assert a_skill(**{"side-effects": None}).side_effects is False

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("name", None, SESkillDefinitionInvalidName),
            ("name", 5, SESkillDefinitionInvalidName),
            ("name", "", SESkillDefinitionInvalidName),
            ("name", "Ticket-plan", SESkillDefinitionInvalidName),
            ("name", "ticket_plan", SESkillDefinitionInvalidName),
            ("name", "ticket plan", SESkillDefinitionInvalidName),
            ("name", "ticket--plan", SESkillDefinitionInvalidName),
            ("name", "-ticket", SESkillDefinitionInvalidName),
            ("name", "ticket-", SESkillDefinitionInvalidName),
            ("name", "1-plan", SESkillDefinitionInvalidName),
            ("description", None, SESkillDefinitionInvalidDescription),
            ("description", 5, SESkillDefinitionInvalidDescription),
            ("description", "", SESkillDefinitionInvalidDescription),
            ("description", "   ", SESkillDefinitionInvalidDescription),
            ("side-effects", "yes", SESkillDefinitionInvalidSideEffects),
            ("side-effects", 1, SESkillDefinitionInvalidSideEffects),
            ("body", None, SESkillDefinitionInvalidBody),
            ("body", 5, SESkillDefinitionInvalidBody),
            ("body", "", SESkillDefinitionInvalidBody),
            ("body", "  \n ", SESkillDefinitionInvalidBody),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_skill(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            a_skill(colour="red")

    def test_round_trip(self) -> None:
        skill = a_skill(**{"side-effects": True})
        dumped = skill.model_dump()
        assert dumped["side-effects"] is True
        assert "side_effects" not in dumped
        assert SkillDefinition.model_validate(dumped) == skill
        assert SkillDefinition.model_validate_json(skill.model_dump_json()) == skill

    def test_the_field_name_is_read_as_well_as_the_key(self) -> None:
        assert a_skill(side_effects=True).side_effects is True

    @pytest.mark.parametrize(
        "description",
        [
            "Plan a ticket of the roadmap.",
            "Use when a ticket must be planned.",
            "Plan a ticket of the roadmap, and Use when asked.",
        ],
    )
    def test_a_description_without_a_use_when_sentence_is_refused(self, description: str) -> None:
        with pytest.raises(SESkillDefinitionInvalidDescription):
            a_skill(description=description)

    def test_a_description_may_hold_template_variables(self) -> None:
        description = "Plan the tickets of {{ project.name }}. Use when a ticket of {{ project.name }} must be planned."
        assert a_skill(description=description).description == description

    def test_a_description_of_the_longest_length_is_accepted(self) -> None:
        assert len(a_skill(description=a_description_of(1536)).description) == 1536

    def test_a_description_longer_than_the_longest_length_is_refused(self) -> None:
        with pytest.raises(SESkillDefinitionInvalidDescription):
            a_skill(description=a_description_of(1537))

    def test_the_model_is_frozen(self) -> None:
        skill = a_skill()
        with pytest.raises(ValidationError):
            skill.name = "other"
