from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel
from hscaffold.model.extension.adapter.pm.linear.payload.exception import SELinearPayloadInvalidSuccess


class LinearPayload(LinearModel):
    """Base of the payload of every Linear mutation: its ``success``.

    Attributes:
        success (bool): Whether the mutation succeeded.

    Notes:
        Each mutation's payload subclasses it and adds the one entity its document selects.
    """

    success: bool = Field(description="Whether the mutation succeeded.")

    @field_validator("success", mode="before")
    def validate_success(cls, value: JsonValue) -> bool:
        """Check that the success flag is a boolean.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SELinearPayloadInvalidSuccess: If the value is not a boolean.
        """
        if not isinstance(value, bool):
            raise SELinearPayloadInvalidSuccess(
                f"Invalid success: {value!r}.",
                "Must be a boolean.",
            )
        return value
