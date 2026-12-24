from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHandoffRefusalException(SEInvalidModelException):
    """Exception raised when an invalid HandoffRefusal is provided."""


class SEHandoffRefusalInvalidFiles(SEInvalidHandoffRefusalException):
    """Exception raised when an invalid ``files`` is provided."""


class SEHandoffRefusalInvalidTask(SEInvalidHandoffRefusalException):
    """Exception raised when an invalid ``task`` is provided."""
