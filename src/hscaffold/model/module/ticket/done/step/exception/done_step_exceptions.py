from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDoneStepException(SEInvalidModelException):
    """Exception raised when an invalid DoneStep is provided."""


class SEDoneStepInvalidCommand(SEInvalidDoneStepException):
    """Exception raised when an invalid ``command`` is provided."""


class SEDoneStepInvalidFolder(SEInvalidDoneStepException):
    """Exception raised when an invalid ``folder`` is provided."""


class SEDoneStepInvalidPack(SEInvalidDoneStepException):
    """Exception raised when an invalid ``pack`` is provided."""
