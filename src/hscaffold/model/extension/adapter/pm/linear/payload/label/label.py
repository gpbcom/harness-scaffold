from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel
from hscaffold.model.extension.adapter.pm.linear.payload.label.exception import (
    SELinearIssueLabelPayloadInvalidIssueLabel,
)
from hscaffold.model.extension.adapter.pm.linear.payload.payload import LinearPayload


class LinearIssueLabelPayload(LinearPayload):
    """The payload of ``IssueLabelCreate``: ``{ success issueLabel { id name } }``.

    Attributes:
        issue_label (Optional[LinearLabel]): The label the mutation created.

    Notes:
        Inherits ``success``. ``None`` is read conservatively (TKT-8 assumption), and the adapter refuses it.
    """

    issue_label: Optional[LinearLabel] = Field(default=None, description="The label the mutation created.")

    @field_validator("issue_label", mode="before")
    def validate_issue_label(cls, value: JsonValue) -> Optional[LinearLabel]:
        """Check that the issue label is absent, a ``LinearLabel`` or its mapping.

        Args:
            value (JsonValue): The raw issue label.

        Returns:
            Optional[LinearLabel]: The issue label, or ``None``.

        Raises:
            SELinearIssueLabelPayloadInvalidIssueLabel: If the value is neither ``None``, a ``LinearLabel``
                nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearLabel):
            return value
        if isinstance(value, dict):
            return LinearLabel.model_validate(value)
        raise SELinearIssueLabelPayloadInvalidIssueLabel(
            f"Invalid issue label: {value!r}.",
            "Must be a label mapping.",
        )
