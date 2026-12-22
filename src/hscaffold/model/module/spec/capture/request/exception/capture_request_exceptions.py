from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCaptureRequestException(SEInvalidModelException):
    """Exception raised when an invalid CaptureRequest is provided."""


class SECaptureRequestInvalidClock(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``clock`` is provided."""


class SECaptureRequestInvalidDevice(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``device`` is provided."""


class SECaptureRequestInvalidEngine(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``engine`` is provided."""


class SECaptureRequestInvalidInterface(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``interface`` is provided."""


class SECaptureRequestInvalidKind(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``kind`` is provided."""


class SECaptureRequestInvalidLocale(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``locale`` is provided."""


class SECaptureRequestInvalidOrigin(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``origin`` is provided."""


class SECaptureRequestInvalidOutput(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``output`` is provided."""


class SECaptureRequestInvalidScreen(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``screen`` is provided."""


class SECaptureRequestInvalidState(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``state`` is provided."""


class SECaptureRequestInvalidTarget(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``target`` is provided."""


class SECaptureRequestInvalidTheme(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``theme`` is provided."""


class SECaptureRequestInvalidTimeoutS(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``timeout_s`` is provided."""


class SECaptureRequestInvalidTimezone(SEInvalidCaptureRequestException):
    """Exception raised when an invalid ``timezone`` is provided."""
