from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPersonaDrawException(SEInvalidModelException):
    """Exception raised when an invalid PersonaDraw is provided."""


class SEPersonaDrawInvalidDenied(SEInvalidPersonaDrawException):
    """Exception raised when an invalid ``denied`` is provided."""


class SEPersonaDrawInvalidPersonas(SEInvalidPersonaDrawException):
    """Exception raised when an invalid ``personas`` is provided."""


class SEPersonaDrawInvalidRefusals(SEInvalidPersonaDrawException):
    """Exception raised when an invalid ``refusals`` is provided."""
