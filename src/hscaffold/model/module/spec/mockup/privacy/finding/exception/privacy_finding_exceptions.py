from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPrivacyFindingException(SEInvalidModelException):
    """Exception raised when an invalid PrivacyFinding is provided."""


class SEPrivacyFindingInvalidKind(SEInvalidPrivacyFindingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPrivacyFindingInvalidText(SEInvalidPrivacyFindingException):
    """Exception raised when an invalid ``text`` is provided."""
