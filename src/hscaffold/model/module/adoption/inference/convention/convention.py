from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.inference.convention.evidence.evidence import ConventionEvidence
from hscaffold.model.module.adoption.inference.convention.exception import (
    SEInferredConventionInvalidEvidence,
    SEInferredConventionInvalidReason,
    SEInferredConventionInvalidStatement,
    SEInferredConventionInvalidStatus,
)


class InferredConvention(BaseModel):
    """A code convention as an agent answers it (UC-F2-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        statement (str): The convention, as the agent states it.
        reason (Optional[str]): Why the agent reports it.
        evidence (List[ConventionEvidence]): The files and lines that show it.
        status (Optional[str]): The status the agent claims, never used to set a rule's status (BR-F2-03).
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    statement: str = Field(description="The convention, as the agent states it.")
    reason: Optional[str] = Field(default=None, description="Why the agent reports the convention.")
    evidence: List[ConventionEvidence] = Field(default=[], description="The files and lines that show it.")
    status: Optional[str] = Field(default=None, description="The status the agent claims, which is ignored.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> str:
        """Check that ``statement`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInferredConventionInvalidStatement: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEInferredConventionInvalidStatement(f"Invalid statement: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEInferredConventionInvalidReason: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEInferredConventionInvalidReason(
                f"Invalid reason: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: JsonValue) -> JsonValue:
        """Check that ``evidence`` is a list, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEInferredConventionInvalidEvidence: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEInferredConventionInvalidEvidence("Invalid evidence.", "Must be a list of files and lines.")
        return list(value)

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> Optional[str]:
        """Check that ``status`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEInferredConventionInvalidStatus: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEInferredConventionInvalidStatus(
                f"Invalid status: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()
