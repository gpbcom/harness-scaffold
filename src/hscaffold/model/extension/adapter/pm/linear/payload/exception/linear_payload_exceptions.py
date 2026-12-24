from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearPayloadException(SEInvalidModelException):
    """Exception raised when an invalid LinearPayload is provided."""


class SELinearPayloadInvalidSuccess(SEInvalidLinearPayloadException):
    """Exception raised when an invalid ``success`` is provided."""
