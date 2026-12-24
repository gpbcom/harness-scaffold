from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.label.exception import (
    SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.label.label import LinearIssueLabelPayload


class LinearIssueLabelCreateAnswer(LinearAnswer):
    """The ``data`` of ``IssueLabelCreate`` (``LinearGraphqlClient.ISSUE_LABEL_CREATE``): ``{ issueLabelCreate { success issueLabel { id name } } }``.

    Attributes:
        issue_label_create (LinearIssueLabelPayload): The payload of the label creation.
    """  # noqa: E501

    issue_label_create: LinearIssueLabelPayload = Field(description="The payload of the label creation.")

    @field_validator("issue_label_create", mode="before")
    def validate_issue_label_create(cls, value: JsonValue) -> LinearIssueLabelPayload:
        """Check that the issue label create is a ``LinearIssueLabelPayload`` or its mapping.

        Args:
            value (JsonValue): The raw issue label create.

        Returns:
            LinearIssueLabelPayload: The issue label create.

        Raises:
            SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate: If the value is neither a ``LinearIssueLabelPayload``
                nor a mapping.
        """
        if isinstance(value, LinearIssueLabelPayload):
            return value
        if isinstance(value, dict):
            return LinearIssueLabelPayload.model_validate(value)
        raise SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate(
            f"Invalid issue label create: {value!r}.",
            "Must be an issue label payload.",
        )
