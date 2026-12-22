from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCaptureCapabilitiesException(SEInvalidModelException):
    """Exception raised when an invalid CaptureCapabilities is provided."""


class SECaptureCapabilitiesInvalidEngines(SEInvalidCaptureCapabilitiesException):
    """Exception raised when an invalid ``engines`` is provided."""


class SECaptureCapabilitiesInvalidFeatures(SEInvalidCaptureCapabilitiesException):
    """Exception raised when an invalid ``features`` is provided."""


class SECaptureCapabilitiesInvalidKinds(SEInvalidCaptureCapabilitiesException):
    """Exception raised when an invalid ``kinds`` is provided."""


class SECaptureCapabilitiesInvalidOrigins(SEInvalidCaptureCapabilitiesException):
    """Exception raised when an invalid ``origins`` is provided."""


class SECaptureCapabilitiesInvalidVersionMajor(SEInvalidCaptureCapabilitiesException):
    """Exception raised when an invalid ``version_major`` is provided."""


class SECaptureCapabilitiesInvalidVersionMinor(SEInvalidCaptureCapabilitiesException):
    """Exception raised when an invalid ``version_minor`` is provided."""
