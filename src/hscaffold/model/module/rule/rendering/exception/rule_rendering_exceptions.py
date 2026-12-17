from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleRenderingException(SEInvalidModelException):
    """Exception raised when an invalid RuleRendering is provided."""


class SERuleRenderingInvalidBytesMax(SEInvalidRuleRenderingException):
    """Exception raised when an invalid ``bytes_max`` is provided."""


class SERuleRenderingInvalidCut(SEInvalidRuleRenderingException):
    """Exception raised when an invalid ``cut`` is provided."""


class SERuleRenderingInvalidPath(SEInvalidRuleRenderingException):
    """Exception raised when an invalid ``path`` is provided."""


class SERuleRenderingInvalidText(SEInvalidRuleRenderingException):
    """Exception raised when an invalid ``text`` is provided."""


class SERuleRenderingInvalidTool(SEInvalidRuleRenderingException):
    """Exception raised when an invalid ``tool`` is provided."""
