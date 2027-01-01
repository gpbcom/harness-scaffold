from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPersonaAnswerException(SEInvalidModelException):
    """Exception raised when an invalid PersonaAnswer is provided."""


class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException):
    """Exception raised when an invalid ``denied`` is provided."""


class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException):
    """Exception raised when an invalid ``personas`` is provided."""


class SEPersonaRecordInvalidUnknownKeys(SEInvalidPersonaAnswerException):
    """Exception raised when an invalid ``unknown-keys`` is provided."""


class SEPersonaRecordInvalidValue(SEInvalidPersonaAnswerException):
    """Exception raised when a value of a persona record is of no JSON type."""
