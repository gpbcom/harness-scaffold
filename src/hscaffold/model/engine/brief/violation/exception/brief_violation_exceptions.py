from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBriefViolationException(SEInvalidModelException):
    """Exception raised when an invalid BriefViolation is provided."""


class SEBriefViolationInvalidKind(SEInvalidBriefViolationException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEBriefViolationInvalidPlaceholder(SEInvalidBriefViolationException):
    """Exception raised when an invalid ``placeholder`` is provided."""


class SEBriefViolationInvalidTemplate(SEInvalidBriefViolationException):
    """Exception raised when an invalid ``template`` is provided."""
