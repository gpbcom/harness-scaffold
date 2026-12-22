from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidInterfaceConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``gui.interfaces``."""


class SEInterfaceConfigInvalidDesignTokens(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.design-tokens`` is not a relative path inside the repository."""


class SEInterfaceConfigInvalidDevices(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.devices`` is not a list of devices with distinct names."""


class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.engine`` is not browser, electron, native or tauri."""


class SEInterfaceConfigInvalidKind(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.kind`` is not desktop, mobile or web."""


class SEInterfaceConfigInvalidName(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.name`` is not letters, digits and hyphens."""


class SEInterfaceConfigInvalidScreensOwner(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.screens-owner`` is not a capability or a phase-zero ticket id."""


class SEInterfaceConfigInvalidThemes(SEInvalidInterfaceConfigException):
    """Raised when ``gui.interfaces.themes`` is not a non-empty list of distinct theme names."""
