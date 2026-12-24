from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStatusPayloadException(SEInvalidModelException):
    """Exception raised when an invalid StatusPayload is provided."""


class SEStatusPayloadInvalidProjectV2Item(SEInvalidStatusPayloadException):
    """Exception raised when an invalid ``project_v2_item`` is provided."""
