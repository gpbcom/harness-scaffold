from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectFactsException(SEInvalidModelException):
    """Exception raised when an invalid ProjectFacts is provided."""


class SEProjectFactsInvalidExisting(SEInvalidProjectFactsException):
    """Exception raised when an invalid ``existing`` is provided."""


class SEProjectFactsInvalidGui(SEInvalidProjectFactsException):
    """Exception raised when an invalid ``gui`` is provided."""


class SEProjectFactsInvalidLanguages(SEInvalidProjectFactsException):
    """Exception raised when an invalid ``languages`` is provided."""


class SEProjectFactsInvalidModules(SEInvalidProjectFactsException):
    """Exception raised when an invalid ``modules`` is provided."""


class SEProjectFactsInvalidOpeningAnswers(SEInvalidProjectFactsException):
    """Exception raised when an invalid ``opening-answers`` is provided."""
