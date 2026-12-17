from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter
from hscaffold.model.extension.pack.hook.set.exception import (
    SEHookSetInvalidChecks,
    SEHookSetInvalidFormatters,
    SEHookSetInvalidPack,
)


class HookSet(BaseModel):
    """The formatters and checks one language pack declares for the hooks.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        pack (str): The pack id.
        formatters (List[HookFormatter]): The formatters, run on each edited file.
        checks (List[HookCheck]): The checks, run on the changed files.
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

    pack: str = Field(description="The pack id.")
    formatters: List[HookFormatter] = Field(
        default_factory=list, description="The formatters, run on each edited file."
    )
    checks: List[HookCheck] = Field(default_factory=list, description="The checks, run on the changed files.")

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> str:
        """Check that the pack id is a non-empty string.

        Args:
            value (JsonValue): The raw pack.

        Returns:
            str: The stripped pack id.

        Raises:
            SEHookSetInvalidPack: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookSetInvalidPack(f"Invalid pack: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("formatters", mode="before")
    def validate_formatters(cls, value: JsonValue) -> List[JsonValue]:
        """Check that the formatters are a list.

        Args:
            value (JsonValue): The raw formatters.

        Returns:
            List[JsonValue]: The list, empty if None.

        Raises:
            SEHookSetInvalidFormatters: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEHookSetInvalidFormatters(f"Invalid formatters: {value!r}.", "Must be a list.")
        return list(value)

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: JsonValue) -> List[JsonValue]:
        """Check that the checks are a list.

        Args:
            value (JsonValue): The raw checks.

        Returns:
            List[JsonValue]: The list, empty if None.

        Raises:
            SEHookSetInvalidChecks: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEHookSetInvalidChecks(f"Invalid checks: {value!r}.", "Must be a list.")
        return list(value)
