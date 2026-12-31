from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFixRoundException(SEInvalidModelException):
    """Exception raised when an invalid FixRound is provided."""


class SEFixRoundInvalidComments(SEInvalidFixRoundException):
    """Exception raised when an invalid ``comments`` is provided."""


class SEFixRoundInvalidGate(SEInvalidFixRoundException):
    """Exception raised when an invalid ``gate`` is provided."""


class SEFixRoundInvalidId(SEInvalidFixRoundException):
    """Exception raised when an invalid ``id`` is provided."""


class SEFixRoundInvalidQaRun(SEInvalidFixRoundException):
    """Exception raised when an invalid ``qa_run`` is provided."""


class SEFixRoundInvalidReason(SEInvalidFixRoundException):
    """Exception raised when an invalid ``reason`` is provided."""
