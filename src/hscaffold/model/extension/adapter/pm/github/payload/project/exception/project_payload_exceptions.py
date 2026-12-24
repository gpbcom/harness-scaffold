from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectPayloadException(SEInvalidModelException):
    """Exception raised when an invalid ProjectPayload is provided."""


class SEProjectPayloadInvalidProjectV2(SEInvalidProjectPayloadException):
    """Exception raised when an invalid ``project_v2`` is provided."""
