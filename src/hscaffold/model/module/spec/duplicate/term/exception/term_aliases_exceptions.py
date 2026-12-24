from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTermAliasesException(SEInvalidModelException):
    """Exception raised when an invalid TermAliases is provided."""


class SETermAliasesInvalidAliases(SEInvalidTermAliasesException):
    """Exception raised when invalid ``aliases`` are provided."""


class SETermAliasesInvalidTerm(SEInvalidTermAliasesException):
    """Exception raised when an invalid ``term`` is provided."""
