from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.payload.exception import SEInvalidLinearPayloadException


class SEInvalidLinearIssueLabelPayloadException(SEInvalidLinearPayloadException):
    """Exception raised when an invalid LinearIssueLabelPayload is provided."""


class SELinearIssueLabelPayloadInvalidIssueLabel(SEInvalidLinearIssueLabelPayloadException):
    """Exception raised when an invalid ``issue_label`` is provided."""
