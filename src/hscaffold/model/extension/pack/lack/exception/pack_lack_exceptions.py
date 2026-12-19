from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackLackException(SEInvalidModelException):
    """Exception raised when an invalid PackLack is provided."""


class SEPackLackInvalidCommand(SEInvalidPackLackException):
    """Exception raised when an invalid ``command`` is provided."""


class SEPackLackInvalidMessage(SEInvalidPackLackException):
    """Exception raised when an invalid ``message`` is provided."""


class SEPackLackInvalidPack(SEInvalidPackLackException):
    """Exception raised when an invalid ``pack`` is provided."""


class SEPackLackInvalidReplacement(SEInvalidPackLackException):
    """Exception raised when an invalid ``replacement`` is provided."""
