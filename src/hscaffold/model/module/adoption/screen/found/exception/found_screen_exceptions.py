from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFoundScreenException(SEInvalidModelException):
    """Exception raised when an invalid FoundScreen is provided."""


class SEFoundScreenInvalidAccounts(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``accounts`` is provided."""


class SEFoundScreenInvalidFile(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``file`` is provided."""


class SEFoundScreenInvalidInterface(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEFoundScreenInvalidKind(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEFoundScreenInvalidLine(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``line`` is provided."""


class SEFoundScreenInvalidOrigin(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``origin`` is provided."""


class SEFoundScreenInvalidPack(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``pack`` is provided."""


class SEFoundScreenInvalidProposed(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``proposed`` is provided."""


class SEFoundScreenInvalidRoute(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``route`` is provided."""


class SEFoundScreenInvalidStates(SEInvalidFoundScreenException):
    """Exception raised when an invalid ``states`` is provided."""


class SEFoundScreenNoSource(SEInvalidFoundScreenException):
    """Exception raised when the source of a screen does not agree with its ``origin``."""
