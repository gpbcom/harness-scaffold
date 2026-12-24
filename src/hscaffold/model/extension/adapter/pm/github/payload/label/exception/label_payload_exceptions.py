from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLabelPayloadException(SEInvalidModelException):
    """Exception raised when an invalid LabelPayload is provided."""


class SELabelPayloadInvalidLabel(SEInvalidLabelPayloadException):
    """Exception raised when an invalid ``label`` is provided."""
