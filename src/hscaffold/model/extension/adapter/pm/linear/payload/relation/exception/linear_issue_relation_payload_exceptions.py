from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.payload.exception import SEInvalidLinearPayloadException


class SEInvalidLinearIssueRelationPayloadException(SEInvalidLinearPayloadException):
    """Exception raised when an invalid LinearIssueRelationPayload is provided."""


class SELinearIssueRelationPayloadInvalidIssueRelation(SEInvalidLinearIssueRelationPayloadException):
    """Exception raised when an invalid ``issue_relation`` is provided."""
