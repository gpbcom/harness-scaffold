from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRenderedRuleFilesException(SEInvalidModelException):
    """Exception raised when an invalid RenderedRuleFiles is provided."""


class SERenderedRuleFilesInvalidTexts(SEInvalidRenderedRuleFilesException):
    """Exception raised when an invalid ``texts`` is provided."""
