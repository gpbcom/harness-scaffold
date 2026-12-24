from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage
from hscaffold.model.extension.adapter.pm.linear.label.holder.exception import (
    SELinearLabelHolderInvalidLabels,
)
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearLabelHolder(LinearModel):
    """A node that holds one page of labels.

    Attributes:
        labels (LinearPage[LinearLabel]): One page of the labels.

    Notes:
        The ``team { labels(...) { nodes { id name } pageInfo { ... } } }`` of ``TeamLabels``.
    """

    labels: LinearPage[LinearLabel] = Field(description="One page of the labels.")

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> LinearPage[LinearLabel]:
        """Check that the labels is a ``LinearPage[LinearLabel]`` or its mapping.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            LinearPage[LinearLabel]: The labels.

        Raises:
            SELinearLabelHolderInvalidLabels: If the value is neither a ``LinearPage[LinearLabel]`` nor a mapping.
        """
        page: Type[LinearPage[LinearLabel]] = LinearPage[LinearLabel]
        if isinstance(value, page):
            return value
        if isinstance(value, dict):
            return LinearPage[LinearLabel].model_validate(value)
        raise SELinearLabelHolderInvalidLabels(
            f"Invalid labels: {value!r}.",
            "Must be a page of labels.",
        )
