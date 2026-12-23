from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFixBlockerException(SEInvalidModelException):
    """Exception raised when an invalid FixBlocker is provided."""


class SEFixBlockerInvalidCheck(SEInvalidFixBlockerException):
    """Exception raised when an invalid ``check`` is provided."""


class SEFixBlockerInvalidFile(SEInvalidFixBlockerException):
    """Exception raised when an invalid ``file`` is provided."""


class SEFixBlockerInvalidLine(SEInvalidFixBlockerException):
    """Exception raised when an invalid ``line`` is provided."""


class SEFixBlockerInvalidSource(SEInvalidFixBlockerException):
    """Exception raised when an invalid ``source`` is provided."""


class SEFixBlockerInvalidText(SEInvalidFixBlockerException):
    """Exception raised when an invalid ``text`` is provided."""


class SEFixBlockerLineWithoutFile(SEInvalidFixBlockerException):
    """Exception raised when a ``line`` is provided with no ``file``."""
