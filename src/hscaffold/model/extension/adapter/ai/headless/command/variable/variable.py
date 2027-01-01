from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.variable.exception import (
    SEEnvironmentVariableInvalidName,
    SEEnvironmentVariableInvalidValue,
)


class EnvironmentVariable(BaseModel):
    """One environment variable a command sets.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and keeps the input out of pydantic errors.
        name (str): The name of the variable, never empty and without ``=``.
        value (str): The value of the variable, kept as given.

    Notes:
        A value may be a secret, so no message of this model quotes it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    name: str = Field(description="The name of the variable.")
    value: str = Field(description="The value of the variable.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string without ``=``, kept as given.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name.

        Raises:
            SEEnvironmentVariableInvalidName: If the value is not such a string.
        """
        if isinstance(value, str) and value and "=" not in value:
            return value
        raise SEEnvironmentVariableInvalidName(
            f"Invalid name: a {type(value).__name__}.",  # noqa: E501
            "Must be a non-empty string without '='.",
        )

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> str:
        """Check that the value is a string, the empty one included, kept as given.

        Args:
            value (JsonValue): The raw value.

        Returns:
            str: The value.

        Raises:
            SEEnvironmentVariableInvalidValue: If the value is no string.
        """
        if isinstance(value, str):
            return value
        raise SEEnvironmentVariableInvalidValue(
            f"Invalid value: a {type(value).__name__}.",  # noqa: E501
            "Must be a string.",
        )
