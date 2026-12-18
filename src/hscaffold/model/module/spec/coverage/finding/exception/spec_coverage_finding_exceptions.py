from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecCoverageFindingException(SEInvalidModelException):
    """Exception raised when an invalid SpecCoverageFinding is provided."""


class SESpecCoverageFindingInvalidFile(SEInvalidSpecCoverageFindingException):
    """Exception raised when an invalid ``file`` is provided."""


class SESpecCoverageFindingInvalidItem(SEInvalidSpecCoverageFindingException):
    """Exception raised when an invalid ``item`` is provided."""


class SESpecCoverageFindingInvalidKind(SEInvalidSpecCoverageFindingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESpecCoverageFindingInvalidLine(SEInvalidSpecCoverageFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SESpecCoverageFindingInvalidReason(SEInvalidSpecCoverageFindingException):
    """Exception raised when an invalid ``reason`` is provided."""


class SESpecCoverageFindingInvalidState(SEInvalidSpecCoverageFindingException):
    """Exception raised when an invalid ``state`` is provided."""
