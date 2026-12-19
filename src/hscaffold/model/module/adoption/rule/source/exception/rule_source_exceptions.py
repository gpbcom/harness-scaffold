from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleSourceException(SEInvalidModelException):
    """Exception raised when an invalid RuleSource is provided."""


class SERuleSourceInvalidExcerpt(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``excerpt`` is provided."""


class SERuleSourceInvalidKind(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``kind`` is provided."""


class SERuleSourceInvalidLineEnd(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``line-end`` is provided."""


class SERuleSourceInvalidLineStart(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``line-start`` is provided."""


class SERuleSourceInvalidPath(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``path`` is provided."""


class SERuleSourceInvalidReadBy(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``read-by`` is provided."""


class SERuleSourceInvalidSetting(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``setting`` is provided."""


class SERuleSourceInvalidTool(SEInvalidRuleSourceException):
    """Exception raised when an invalid ``tool`` is provided."""
