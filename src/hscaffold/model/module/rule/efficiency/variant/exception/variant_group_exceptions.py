from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVariantGroupException(SEInvalidModelException):
    """Exception raised when an invalid VariantGroup is provided."""


class SEVariantGroupInvalidContext(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``context`` is provided."""


class SEVariantGroupInvalidCost(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``cost`` is provided."""


class SEVariantGroupInvalidFindings(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEVariantGroupInvalidKind(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEVariantGroupInvalidRework(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``rework`` is provided."""


class SEVariantGroupInvalidSteps(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``steps`` is provided."""


class SEVariantGroupInvalidTimeS(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``time_s`` is provided."""


class SEVariantGroupInvalidTokens(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``tokens`` is provided."""


class SEVariantGroupInvalidValue(SEInvalidVariantGroupException):
    """Exception raised when an invalid ``value`` is provided."""
