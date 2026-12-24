from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.issue.relation.relation import LinearIssueRelation
from hscaffold.model.extension.adapter.pm.linear.payload.payload import LinearPayload
from hscaffold.model.extension.adapter.pm.linear.payload.relation.exception import (
    SELinearIssueRelationPayloadInvalidIssueRelation,
)


class LinearIssueRelationPayload(LinearPayload):
    """The payload of ``IssueRelationCreate``: ``{ success issueRelation { id type } }``.

    Attributes:
        issue_relation (Optional[LinearIssueRelation]): The relation the mutation created.

    Notes:
        Inherits ``success``. ``None`` is read conservatively (TKT-8 assumption: the schema is not quoted by the
        specifications).
    """

    issue_relation: Optional[LinearIssueRelation] = Field(
        default=None, description="The relation the mutation created."
    )

    @field_validator("issue_relation", mode="before")
    def validate_issue_relation(cls, value: JsonValue) -> Optional[LinearIssueRelation]:
        """Check that the issue relation is absent, a ``LinearIssueRelation`` or its mapping.

        Args:
            value (JsonValue): The raw issue relation.

        Returns:
            Optional[LinearIssueRelation]: The issue relation, or ``None``.

        Raises:
            SELinearIssueRelationPayloadInvalidIssueRelation: If the value is neither ``None``, a
                ``LinearIssueRelation`` nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearIssueRelation):
            return value
        if isinstance(value, dict):
            return LinearIssueRelation.model_validate(value)
        raise SELinearIssueRelationPayloadInvalidIssueRelation(
            f"Invalid issue relation: {value!r}.",
            "Must be a relation mapping.",
        )
