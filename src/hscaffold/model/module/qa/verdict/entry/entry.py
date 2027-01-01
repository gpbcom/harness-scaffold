from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.enums import PersonaVerdict
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.entry.exception import (
    SEPersonaVerdictEntryInvalidPersonaId,
    SEPersonaVerdictEntryInvalidVerdict,
)


class PersonaVerdictEntry(QaModel):
    """The verdict of one persona, where a model would otherwise hold a dictionary (D66).

    Attributes:
        persona_id (str): The ID of the persona, never empty.
        verdict (PersonaVerdict): The verdict of the persona.
    """

    persona_id: str = Field(description="The ID of the persona.")
    verdict: PersonaVerdict = Field(description="The verdict of the persona.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("persona_id", mode="before")
    def validate_persona_id(cls, value: JsonValue) -> str:
        """Check that ``persona-id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped persona ID.

        Raises:
            SEPersonaVerdictEntryInvalidPersonaId: If the value is no non-empty string.
        """
        text = cls._text(value)
        if text is None:
            raise SEPersonaVerdictEntryInvalidPersonaId(
                f"Invalid persona-id: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> PersonaVerdict:
        """Check that ``verdict`` is a persona verdict or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PersonaVerdict: The verdict.

        Raises:
            SEPersonaVerdictEntryInvalidVerdict: If the value is no persona verdict.
        """
        verdict = cls._member(value, PersonaVerdict)
        if verdict is None:
            allowed = ", ".join(member.value for member in PersonaVerdict)
            raise SEPersonaVerdictEntryInvalidVerdict(f"Invalid verdict: {value!r}.", f"Must be one of {allowed}.")
        return verdict
