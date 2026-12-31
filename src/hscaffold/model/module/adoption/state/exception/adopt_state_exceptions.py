from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAdoptStateException(SEInvalidModelException):
    """Exception raised when an invalid AdoptState is provided."""


class SEAdoptStateInvalidExtends(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``extends`` is provided."""


class SEAdoptStateInvalidImportFrom(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``import-from`` is provided."""


class SEAdoptStateInvalidInference(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``inference`` is provided."""


class SEAdoptStateInvalidNotRead(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``not_read`` is provided."""


class SEAdoptStateInvalidRoot(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``root`` is provided."""


class SEAdoptStateInvalidRules(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``rules`` is provided."""


class SEAdoptStateInvalidScan(SEInvalidAdoptStateException):
    """Exception raised when an invalid ``scan`` is provided."""
