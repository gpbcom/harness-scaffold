from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPersonaDeviceException(SEInvalidModelException):
    """Exception raised when an invalid PersonaDevice is provided."""


class SEPersonaDeviceInvalidTerminal(SEInvalidPersonaDeviceException):
    """Exception raised when an invalid ``terminal`` is provided."""


class SEPersonaDeviceInvalidViewport(SEInvalidPersonaDeviceException):
    """Exception raised when an invalid ``viewport`` is provided."""


class SEPersonaDeviceNoSize(SEInvalidPersonaDeviceException):
    """Exception raised when neither ``viewport`` nor ``terminal`` is provided."""
