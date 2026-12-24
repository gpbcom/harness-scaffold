from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardStatesException(SEInvalidModelException):
    """Exception raised when an invalid BoardStates is provided."""


class SEBoardStatesDuplicateTicket(SEInvalidBoardStatesException):
    """Exception raised when two entries share a roadmap id."""


class SEBoardStatesInvalidEntries(SEInvalidBoardStatesException):
    """Exception raised when an invalid ``entries`` is provided."""
