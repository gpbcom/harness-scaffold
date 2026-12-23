from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictPageException(SEInvalidModelException):
    """Exception raised when an invalid VerdictPage is provided."""


class SEVerdictPageCountMismatch(SEInvalidVerdictPageException):
    """Exception raised when a VerdictPage is inconsistent."""


class SEVerdictPageInvalidChecks(SEInvalidVerdictPageException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEVerdictPageInvalidOffset(SEInvalidVerdictPageException):
    """Exception raised when an invalid ``offset`` is provided."""


class SEVerdictPageInvalidSize(SEInvalidVerdictPageException):
    """Exception raised when an invalid ``size_items`` is provided."""


class SEVerdictPageInvalidTotal(SEInvalidVerdictPageException):
    """Exception raised when an invalid ``total`` is provided."""
