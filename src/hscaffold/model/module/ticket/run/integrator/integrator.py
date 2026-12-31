from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.run.integrator.exception import (
    SEIntegratorAnswerInvalidAssumptions,
    SEIntegratorAnswerInvalidBlockedBy,
    SEIntegratorAnswerInvalidProblem,
)


class IntegratorAnswer(BaseModel):
    """The structured answer of the integrator agent, without the ``status`` the one-shot call reads first.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        blocked_by (List[str]): What blocks the integration, one ``<path>: <what to change>`` per entry.
        assumptions (List[str]): The assumptions the integrator made.
        problem (Optional[str]): Why the integration failed, ``None`` meaning it did not.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    blocked_by: List[str] = Field(
        default_factory=list, description="What blocks the integration, one '<path>: <what to change>' per entry."
    )
    assumptions: List[str] = Field(default_factory=list, description="The assumptions the integrator made.")
    problem: Optional[str] = Field(default=None, description="Why the integration failed, empty when it did not.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("blocked_by", mode="before")
    def validate_blocked_by(cls, value: JsonValue) -> List[str]:
        """Check that ``blocked_by`` is a list of non-blank strings, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped entries, empty for ``None``.

        Raises:
            SEIntegratorAnswerInvalidBlockedBy: If the value is no list, or an entry is no string or is blank.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEIntegratorAnswerInvalidBlockedBy(
                f"Invalid blocked-by: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: JsonValue) -> List[str]:
        """Check that ``assumptions`` is a list of non-blank strings, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped entries, empty for ``None``.

        Raises:
            SEIntegratorAnswerInvalidAssumptions: If the value is no list, or an entry is no string or is blank.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEIntegratorAnswerInvalidAssumptions(
                f"Invalid assumptions: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @field_validator("problem", mode="before")
    def validate_problem(cls, value: JsonValue) -> Optional[str]:
        """Check that ``problem`` is a string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, ``None`` for ``None`` or a blank string.

        Raises:
            SEIntegratorAnswerInvalidProblem: If the value is no string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEIntegratorAnswerInvalidProblem(f"Invalid problem: {value!r}.", "Must be a string or empty.")
        return value.strip() or None
