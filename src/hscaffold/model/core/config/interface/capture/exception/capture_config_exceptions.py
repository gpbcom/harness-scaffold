from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidCaptureConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``gui.capture``."""


class SECaptureConfigInvalidClock(SEInvalidCaptureConfigException):
    """Raised when ``gui.capture.clock`` is not a UTC instant such as 2026-01-15T09:00:00Z."""


class SECaptureConfigInvalidLocale(SEInvalidCaptureConfigException):
    """Raised when ``gui.capture.locale`` is not a locale code."""


class SECaptureConfigInvalidTimeoutS(SEInvalidCaptureConfigException):
    """Raised when ``gui.capture.timeout-s`` is not a whole number of at least one."""


class SECaptureConfigInvalidTimezone(SEInvalidCaptureConfigException):
    """Raised when ``gui.capture.timezone`` is not a time zone name."""
