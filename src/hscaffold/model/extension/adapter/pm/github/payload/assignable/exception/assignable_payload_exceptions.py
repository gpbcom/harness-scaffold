from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAssignablePayloadException(SEInvalidModelException):
    """Exception raised when an invalid AssignablePayload is provided."""


class SEAssignablePayloadInvalidAssignable(SEInvalidAssignablePayloadException):
    """Exception raised when an invalid ``assignable`` is provided."""
