from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPartCountException(SEInvalidModelException):
    """Exception raised when an invalid PartCount is provided."""


class SEPartCountInvalidCount(SEInvalidPartCountException):
    """Exception raised when an invalid ``count`` is provided."""


class SEPartCountInvalidPart(SEInvalidPartCountException):
    """Exception raised when an invalid ``part`` is provided."""


class SEPartCountUnbalanced(SEInvalidPartCountException):
    """Exception raised when the states of a part do not add up to its topics."""
