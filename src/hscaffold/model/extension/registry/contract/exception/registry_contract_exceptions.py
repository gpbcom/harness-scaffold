from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRegistryContractException(SEInvalidModelException):
    """Exception raised when an invalid RegistryContract is provided."""


class SERegistryContractInvalidInterfaceVersions(SEInvalidRegistryContractException):
    """Exception raised when an invalid ``interface_versions`` is provided."""


class SERegistryContractInvalidKind(SEInvalidRegistryContractException):
    """Exception raised when an invalid ``kind`` is provided."""


class SERegistryContractInvalidOperations(SEInvalidRegistryContractException):
    """Exception raised when an invalid ``operations`` is provided."""
