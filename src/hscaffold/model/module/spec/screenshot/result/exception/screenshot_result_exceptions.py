from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenshotResultException(SEInvalidModelException):
    """Exception raised when an invalid ScreenshotResult is provided."""


class SEScreenshotResultInvalidDevice(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``device`` is provided."""


class SEScreenshotResultInvalidMessage(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``message`` is provided."""


class SEScreenshotResultInvalidOutcome(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEScreenshotResultInvalidPath(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``path`` is provided."""


class SEScreenshotResultInvalidPersona(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEScreenshotResultInvalidScreen(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEScreenshotResultInvalidState(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``state`` is provided."""


class SEScreenshotResultInvalidTheme(SEInvalidScreenshotResultException):
    """Exception raised when an invalid ``theme`` is provided."""
