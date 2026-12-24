from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.step.option.exception import (
    SEAdoptOptionsInvalidAssumeYes,
    SEAdoptOptionsInvalidDryRun,
)


class AdoptOptions(BaseModel):
    """The options of ``hscaffold adopt`` that the flow gives to every step.

    Attributes:
        assume_yes (bool): Whether --yes was given.
        dry_run (bool): Whether --dry-run was given.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    assume_yes: bool = Field(default=False, description="Whether --yes was given.")
    dry_run: bool = Field(default=False, description="Whether --dry-run was given.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("assume_yes", mode="before")
    def validate_assume_yes(cls, value: JsonValue) -> bool:
        """Check that ``assume_yes`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The boolean, ``False`` for ``None``.

        Raises:
            SEAdoptOptionsInvalidAssumeYes: If the value is neither a boolean nor ``None``.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEAdoptOptionsInvalidAssumeYes(f"Invalid assume_yes: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("dry_run", mode="before")
    def validate_dry_run(cls, value: JsonValue) -> bool:
        """Check that ``dry_run`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The boolean, ``False`` for ``None``.

        Raises:
            SEAdoptOptionsInvalidDryRun: If the value is neither a boolean nor ``None``.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEAdoptOptionsInvalidDryRun(f"Invalid dry_run: {value!r}.", "Must be a boolean.")
        return value
