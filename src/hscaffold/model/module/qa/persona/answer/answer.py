from __future__ import annotations

# Standard library imports
from typing import Dict, List, Mapping

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.persona.answer.exception import (
    SEPersonaAnswerInvalidDenied,
    SEPersonaAnswerInvalidPersonas,
)


class PersonaAnswer(BaseModel):
    """The structured result of the persona writer's one-shot call.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        personas (List[Dict[str, JsonValue]]): The persona records the agent drew, validated later by PersonaRoster.
        denied (List[str]): The paths of every read that was refused.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    personas: List[Dict[str, JsonValue]] = Field(
        description="The persona records the agent drew, validated later by PersonaRoster."
    )
    denied: List[str] = Field(default=[], description="The paths of every read that was refused.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("personas", mode="before")
    def validate_personas(cls, value: JsonValue) -> JsonValue:
        """Check that ``personas`` is a list of mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The records, as a list.

        Raises:
            SEPersonaAnswerInvalidPersonas: If the value is not a list of mappings.
        """
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, Mapping) for item in value):
            raise SEPersonaAnswerInvalidPersonas(f"Invalid personas: {value!r}.", "Must be a list of mappings.")
        return list(value)

    @field_validator("denied", mode="before")
    def validate_denied(cls, value: JsonValue) -> List[str]:
        """Check that ``denied`` is a list of strings, or is ``None``, strip them and drop the blank ones.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths, empty for the default.

        Raises:
            SEPersonaAnswerInvalidDenied: If the value is not a list of strings.
        """
        if value is None:
            return []
        items = value if isinstance(value, (list, tuple)) else None
        texts = [item.strip() for item in items or [] if isinstance(item, str)]
        if items is None or len(texts) != len(items):
            raise SEPersonaAnswerInvalidDenied(f"Invalid denied: {value!r}.", "Must be a list of strings.")
        return [text for text in texts if text]
