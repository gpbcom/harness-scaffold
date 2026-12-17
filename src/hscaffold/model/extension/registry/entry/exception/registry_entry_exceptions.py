from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRegistryEntryException(SEInvalidModelException):
    """Exception raised when an invalid RegistryEntry is provided."""


class SERegistryEntryInvalidInterfaceVersion(SEInvalidRegistryEntryException):
    """Exception raised when an invalid ``interface_version`` is provided."""


class SERegistryEntryInvalidKind(SEInvalidRegistryEntryException):
    """Exception raised when an invalid ``kind`` is provided."""


class SERegistryEntryInvalidName(SEInvalidRegistryEntryException):
    """Exception raised when an invalid ``name`` is provided."""


class SERegistryEntryInvalidPackage(SEInvalidRegistryEntryException):
    """Exception raised when an invalid ``package`` is provided."""


class SERegistryEntryInvalidPackageVersion(SEInvalidRegistryEntryException):
    """Exception raised when an invalid ``package_version`` is provided."""


class SERegistryEntryInvalidTarget(SEInvalidRegistryEntryException):
    """Exception raised when an invalid ``target`` is provided."""
