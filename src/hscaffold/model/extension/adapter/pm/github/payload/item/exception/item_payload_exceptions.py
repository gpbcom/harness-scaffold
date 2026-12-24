from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidItemPayloadException(SEInvalidModelException):
    """Exception raised when an invalid ItemPayload is provided."""


class SEItemPayloadInvalidItem(SEInvalidItemPayloadException):
    """Exception raised when an invalid ``item`` is provided."""
