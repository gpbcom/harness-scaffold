from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.draw.exception import (
    SEPersonaDrawInvalidDenied,
    SEPersonaDrawInvalidPersonas,
    SEPersonaDrawInvalidRefusals,
)
from hscaffold.model.module.qa.persona.persona import QaPersona


class PersonaDraw(BaseModel):
    """What one draw of the persona agent gave.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        personas (List[QaPersona]): The personas the roster accepted.
        refusals (List[str]): The reasons the records refused by the roster were refused.
        denied (List[str]): The paths of the reads the tool denied the agent.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    personas: List[QaPersona] = Field(default_factory=list, description="The personas the roster accepted.")
    refusals: List[str] = Field(
        default_factory=list, description="The reasons the records refused by the roster were refused."
    )
    denied: List[str] = Field(default_factory=list, description="The paths of the reads the tool denied the agent.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("personas", mode="before")
    def validate_personas(cls, value: Union[JsonValue, List[QaPersona]]) -> List[QaPersona]:
        """Check that ``personas`` lists personas, or is ``None``.

        Args:
            value (Union[JsonValue, List[QaPersona]]): The raw input.

        Returns:
            List[QaPersona]: The personas, empty for the default.

        Raises:
            SEPersonaDrawInvalidPersonas: If the value is not a list of personas.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEPersonaDrawInvalidPersonas(f"Invalid personas: {value!r}.", "Must be a list of personas.")
        try:
            return [QaPersona.model_validate(item) for item in value]
        except (SEInvalidModelException, ValidationError) as error:
            raise SEPersonaDrawInvalidPersonas(
                f"Invalid personas: {type(error).__name__}.", "Must be a list of personas."
            ) from error

    @field_validator("refusals", mode="before")
    def validate_refusals(cls, value: JsonValue) -> List[str]:
        """Check that ``refusals`` lists non-empty strings, or is ``None``, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped reasons, empty for the default.

        Raises:
            SEPersonaDrawInvalidRefusals: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        texts = QaModel._texts(value, 0)
        if texts is None:
            raise SEPersonaDrawInvalidRefusals(f"Invalid refusals: {value!r}.", "Must be a list of non-empty strings.")
        return texts

    @field_validator("denied", mode="before")
    def validate_denied(cls, value: JsonValue) -> List[str]:
        """Check that ``denied`` lists non-empty strings, or is ``None``, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths, empty for the default.

        Raises:
            SEPersonaDrawInvalidDenied: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        texts = QaModel._texts(value, 0)
        if texts is None:
            raise SEPersonaDrawInvalidDenied(f"Invalid denied: {value!r}.", "Must be a list of non-empty strings.")
        return texts
