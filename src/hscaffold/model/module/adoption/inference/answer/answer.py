from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.inference.answer.exception import SEInferenceAnswerInvalidConventions


class InferenceAnswer(BaseModel):
    """The structured answer of the convention analyst (REQ-T06-20).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        conventions (List[JsonValue]): The conventions the agent inferred, each item read one by one by
            ``InferenceAnswerReader``.

    Notes:
        - The items stay raw, so that one invalid convention does not lose the others.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    conventions: List[JsonValue] = Field(
        description="The conventions the agent inferred, each item read one by one by InferenceAnswerReader."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("conventions", mode="before")
    def validate_conventions(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``conventions`` is a list, leaving its items as they are.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JsonValue]: The items, as a list.

        Raises:
            SEInferenceAnswerInvalidConventions: If the value is no list and no tuple.
        """
        if not isinstance(value, (list, tuple)):
            raise SEInferenceAnswerInvalidConventions(f"Invalid conventions: {value!r}.", "Must be a list.")
        return list(value)
