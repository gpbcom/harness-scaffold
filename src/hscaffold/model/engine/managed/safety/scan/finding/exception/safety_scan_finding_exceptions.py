from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSafetyScanFindingException(SEInvalidModelException):
    """Exception raised when an invalid SafetyScanFinding is provided."""


class SESafetyScanFindingInvalidCheck(SEInvalidSafetyScanFindingException):
    """Exception raised when an invalid ``check`` is provided."""


class SESafetyScanFindingInvalidKind(SEInvalidSafetyScanFindingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESafetyScanFindingInvalidLine(SEInvalidSafetyScanFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SESafetyScanFindingInvalidPath(SEInvalidSafetyScanFindingException):
    """Exception raised when an invalid ``path`` is provided."""


class SESafetyScanFindingInvalidWhat(SEInvalidSafetyScanFindingException):
    """Exception raised when an invalid ``what`` is provided."""
