from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.account.account import LinearAccount
from hscaffold.model.extension.adapter.pm.linear.account.user.exception import (
    SELinearUserInvalidActive,
)


class LinearUser(LinearAccount):
    """One Linear user as ``Users`` selects it: ``{ id name displayName email active }``.

    Attributes:
        active (bool): Whether the user is active.

    Notes:
        Inherits ``id``, ``name``, ``display_name``, ``email`` and their validators from ``LinearAccount``, which raise
        the ``SELinearAccountInvalid*`` exceptions.
    """

    active: bool = Field(description="Whether the user is active.")

    @field_validator("active", mode="before")
    def validate_active(cls, value: JsonValue) -> bool:
        """Check that the active flag is a boolean.

        Args:
            value (JsonValue): The raw active flag.

        Returns:
            bool: The active flag.

        Raises:
            SELinearUserInvalidActive: If the value is not a ``bool``.
        """
        if not isinstance(value, bool):
            raise SELinearUserInvalidActive(
                f"Invalid active: {value!r}.",
                "Must be a boolean.",
            )
        return value
