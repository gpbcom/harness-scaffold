from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.payload.exception import SEInvalidLinearPayloadException


class SEInvalidLinearProjectPayloadException(SEInvalidLinearPayloadException):
    """Exception raised when an invalid LinearProjectPayload is provided."""


class SELinearProjectPayloadInvalidProject(SEInvalidLinearProjectPayloadException):
    """Exception raised when an invalid ``project`` is provided."""
