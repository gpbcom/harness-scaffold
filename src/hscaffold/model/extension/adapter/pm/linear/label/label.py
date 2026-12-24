from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.label.exception import SELinearLabelInvalidId, SELinearLabelInvalidName
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearLabel(LinearModel):
    """One Linear label as every document selects it: ``{ id name }``.

    Attributes:
        id (str): Linear's id of the label.
        name (str): The name of the label.

    Notes:
        - Node of an issue's ``labels``, of a team's ``labels`` and the ``issueLabel`` of ``IssueLabelCreate``.
    """

    id: str = Field(description="Linear's id of the label.")
    name: str = Field(description="The name of the label.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearLabelInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearLabelInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SELinearLabelInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearLabelInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
