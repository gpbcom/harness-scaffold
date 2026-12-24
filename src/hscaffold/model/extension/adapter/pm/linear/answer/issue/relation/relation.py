from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.relation.exception import (
    SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.relation.relation import LinearIssueRelationPayload


class LinearIssueRelationCreateAnswer(LinearAnswer):
    """The ``data`` of ``IssueRelationCreate`` (``LinearGraphqlClient.ISSUE_RELATION_CREATE``): ``{ issueRelationCreate { success issueRelation { id type } } }``.

    Attributes:
        issue_relation_create (LinearIssueRelationPayload): The payload of the relation creation.
    """  # noqa: E501

    issue_relation_create: LinearIssueRelationPayload = Field(description="The payload of the relation creation.")

    @field_validator("issue_relation_create", mode="before")
    def validate_issue_relation_create(cls, value: JsonValue) -> LinearIssueRelationPayload:
        """Check that the issue relation create is a ``LinearIssueRelationPayload`` or its mapping.

        Args:
            value (JsonValue): The raw issue relation create.

        Returns:
            LinearIssueRelationPayload: The issue relation create.

        Raises:
            SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate: If the value is neither a
                ``LinearIssueRelationPayload`` nor a mapping.
        """
        if isinstance(value, LinearIssueRelationPayload):
            return value
        if isinstance(value, dict):
            return LinearIssueRelationPayload.model_validate(value)
        raise SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate(
            f"Invalid issue relation create: {value!r}.",
            "Must be an issue relation payload.",
        )
