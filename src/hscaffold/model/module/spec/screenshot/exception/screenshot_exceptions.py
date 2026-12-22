from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenshotException(SEInvalidModelException):
    """Exception raised when an invalid Screenshot is provided."""


class SEScreenshotInvalidDevice(SEInvalidScreenshotException):
    """Exception raised when an invalid ``device`` is provided."""


class SEScreenshotInvalidInterface(SEInvalidScreenshotException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEScreenshotInvalidMockup(SEInvalidScreenshotException):
    """Exception raised when an invalid ``mockup`` is provided."""


class SEScreenshotInvalidOrigin(SEInvalidScreenshotException):
    """Exception raised when an invalid ``origin`` is provided."""


class SEScreenshotInvalidPath(SEInvalidScreenshotException):
    """Exception raised when an invalid ``path`` is provided."""


class SEScreenshotInvalidPersona(SEInvalidScreenshotException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEScreenshotInvalidScreen(SEInvalidScreenshotException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEScreenshotInvalidSources(SEInvalidScreenshotException):
    """Exception raised when an invalid ``sources`` is provided."""


class SEScreenshotInvalidState(SEInvalidScreenshotException):
    """Exception raised when an invalid ``state`` is provided."""


class SEScreenshotInvalidTheme(SEInvalidScreenshotException):
    """Exception raised when an invalid ``theme`` is provided."""
