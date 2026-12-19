from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidDeviceConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``gui.interfaces.devices``."""


class SEDeviceConfigInvalidHeightPx(SEInvalidDeviceConfigException):
    """Raised when ``gui.interfaces.devices.height-px`` is not a whole number of at least one."""


class SEDeviceConfigInvalidMobile(SEInvalidDeviceConfigException):
    """Raised when ``gui.interfaces.devices.mobile`` is not a boolean."""


class SEDeviceConfigInvalidName(SEInvalidDeviceConfigException):
    """Raised when ``gui.interfaces.devices.name`` is not letters, digits and hyphens."""


class SEDeviceConfigInvalidScaleFactor(SEInvalidDeviceConfigException):
    """Raised when ``gui.interfaces.devices.scale-factor`` is not a number greater than zero."""


class SEDeviceConfigInvalidWidthPx(SEInvalidDeviceConfigException):
    """Raised when ``gui.interfaces.devices.width-px`` is not a whole number of at least one."""


class SEDeviceConfigNoSize(SEInvalidDeviceConfigException):
    """Raised when a device that is not mobile, tablet or desktop gives no width or no height."""
