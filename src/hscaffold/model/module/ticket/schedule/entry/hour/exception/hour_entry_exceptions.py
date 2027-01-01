from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHourEntryException(SEInvalidModelException):
    """Exception raised when an invalid HourEntry is provided."""


class SEHourEntryInvalidHoursH(SEInvalidHourEntryException):
    """Exception raised when an invalid ``hours_h`` is provided."""


class SEHourEntryInvalidKey(SEInvalidHourEntryException):
    """Exception raised when an invalid ``key`` is provided."""
