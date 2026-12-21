from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGlossaryTermException(SEInvalidModelException):
    """Exception raised when an invalid GlossaryTerm is provided."""


class SEGlossaryTermInvalidAliases(SEInvalidGlossaryTermException):
    """Exception raised when an invalid ``aliases`` is provided."""


class SEGlossaryTermInvalidDefinition(SEInvalidGlossaryTermException):
    """Exception raised when an invalid ``definition`` is provided."""


class SEGlossaryTermInvalidPages(SEInvalidGlossaryTermException):
    """Exception raised when an invalid ``pages`` is provided."""


class SEGlossaryTermInvalidTerm(SEInvalidGlossaryTermException):
    """Exception raised when an invalid ``term`` is provided."""
