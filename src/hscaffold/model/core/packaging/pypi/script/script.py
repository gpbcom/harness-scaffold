from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.pypi.script.exception import (
    SEConsoleScriptInvalidName,
    SEConsoleScriptInvalidTarget,
)


class ConsoleScript(BaseModel):
    """One console script of a wheel.

    Attributes:
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): The script's name.
        target (str): What the script runs.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The name of the console script.")
    target: str = Field(description="What the console script runs.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a text that is not empty.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEConsoleScriptInvalidName: If the value is not a text or is empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEConsoleScriptInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a non-empty text.",
        )

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> str:
        """Check that the target is a text that is not empty.

        Args:
            value (JsonValue): The raw target.

        Returns:
            str: The target, stripped.

        Raises:
            SEConsoleScriptInvalidTarget: If the value is not a text or is empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEConsoleScriptInvalidTarget(
            f"Invalid target: {value!r}.",
            "Must be a non-empty text.",
        )
