from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFigureSideException(SEInvalidModelException):
    """Exception raised when an invalid FigureSide is provided."""


class SEFigureSideInvalidCost(SEInvalidFigureSideException):
    """Exception raised when an invalid ``cost`` is provided."""


class SEFigureSideInvalidFindings(SEInvalidFigureSideException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEFigureSideInvalidRework(SEInvalidFigureSideException):
    """Exception raised when an invalid ``rework`` is provided."""


class SEFigureSideInvalidTickets(SEInvalidFigureSideException):
    """Exception raised when an invalid ``tickets`` is provided."""


class SEFigureSideInvalidTimeS(SEInvalidFigureSideException):
    """Exception raised when an invalid ``time_s`` is provided."""


class SEFigureSideInvalidTokens(SEInvalidFigureSideException):
    """Exception raised when an invalid ``tokens`` is provided."""
