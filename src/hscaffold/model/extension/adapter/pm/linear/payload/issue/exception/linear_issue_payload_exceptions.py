from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.payload.exception import SEInvalidLinearPayloadException


class SEInvalidLinearIssuePayloadException(SEInvalidLinearPayloadException):
    """Exception raised when an invalid LinearIssuePayload is provided."""


class SELinearIssuePayloadInvalidIssue(SEInvalidLinearIssuePayloadException):
    """Exception raised when an invalid ``issue`` is provided."""
