from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenshotEntryException(SEInvalidModelException):
    """Exception raised when an invalid ScreenshotEntry is provided."""


class SEScreenshotEntryInvalidAccount(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``account`` is provided."""


class SEScreenshotEntryInvalidBrowser(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``browser`` is provided."""


class SEScreenshotEntryInvalidDevice(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``device`` is provided."""


class SEScreenshotEntryInvalidDigest(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``digest`` is provided."""


class SEScreenshotEntryInvalidHeightPx(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``height_px`` is provided."""


class SEScreenshotEntryInvalidOrigin(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``origin`` is provided."""


class SEScreenshotEntryInvalidPath(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``path`` is provided."""


class SEScreenshotEntryInvalidPersona(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEScreenshotEntryInvalidRoute(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``route`` is provided."""


class SEScreenshotEntryInvalidScreen(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEScreenshotEntryInvalidSources(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``sources`` is provided."""


class SEScreenshotEntryInvalidState(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``state`` is provided."""


class SEScreenshotEntryInvalidSystem(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``system`` is provided."""


class SEScreenshotEntryInvalidTheme(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``theme`` is provided."""


class SEScreenshotEntryInvalidWidthPx(SEInvalidScreenshotEntryException):
    """Exception raised when an invalid ``width_px`` is provided."""
