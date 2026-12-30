from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.fix.check.exception import (
    SEClaimCheckResultInvalidOutput,
    SEClaimCheckResultInvalidPassed,
)


class ClaimCheckResult(BaseModel):
    """One run of a blocker claim's check (BR-F5-15).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        passed (Optional[bool]): True when the check passed, False when it failed, None when it could not
            run.
        output (str): The output of the run.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    passed: Optional[bool] = Field(default=None, description="Whether the check passed, None when it could not run.")
    output: str = Field(default="", description="The output of the run.")

    @field_validator("passed", mode="before")
    def validate_passed(cls, value: JsonValue) -> Optional[bool]:
        """Check that ``passed`` is a boolean, or None.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[bool]: The value.

        Raises:
            SEClaimCheckResultInvalidPassed: If the value is neither a boolean nor None.
        """
        if value is not None and not isinstance(value, bool):
            raise SEClaimCheckResultInvalidPassed(f"Invalid passed: {value!r}.", "Must be a boolean or None.")
        return value

    @field_validator("output", mode="before")
    def validate_output(cls, value: JsonValue) -> str:
        """Check that ``output`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped output, or an empty string for None.

        Raises:
            SEClaimCheckResultInvalidOutput: If the value is neither None nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEClaimCheckResultInvalidOutput(f"Invalid output: {value!r}.", "Must be a string.")
        return value.strip()

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def ran(self) -> bool:
        """Tell whether the check ran.

        Returns:
            bool: True when it passed or failed.
        """
        return self.passed is not None
