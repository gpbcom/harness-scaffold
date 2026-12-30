from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCaptureSettingsException(SEInvalidModelException):
    """Exception raised when an invalid CaptureSettings is provided."""


class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException):
    """Exception raised when an invalid ``base_url`` is provided."""


class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException):
    """Exception raised when an invalid ``executable`` is provided."""


class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException):
    """Exception raised when an invalid ``limit`` is provided."""
