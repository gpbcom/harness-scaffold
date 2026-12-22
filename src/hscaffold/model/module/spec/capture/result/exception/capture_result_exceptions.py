from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCaptureResultException(SEInvalidModelException):
    """Exception raised when an invalid CaptureResult is provided."""


class SECaptureResultInvalidBlockedRequests(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``blocked_requests`` is provided."""


class SECaptureResultInvalidBrowser(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``browser`` is provided."""


class SECaptureResultInvalidDigest(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``digest`` is provided."""


class SECaptureResultInvalidDurationMs(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``duration_ms`` is provided."""


class SECaptureResultInvalidHeightPx(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``height_px`` is provided."""


class SECaptureResultInvalidOutput(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``output`` is provided."""


class SECaptureResultInvalidSystem(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``system`` is provided."""


class SECaptureResultInvalidWarnings(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``warnings`` is provided."""


class SECaptureResultInvalidWidthPx(SEInvalidCaptureResultException):
    """Exception raised when an invalid ``width_px`` is provided."""
