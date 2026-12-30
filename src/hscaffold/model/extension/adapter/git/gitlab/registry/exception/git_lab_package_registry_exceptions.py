from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabPackageRegistryException(SEInvalidModelException):
    """Exception raised when an invalid GitLabPackageRegistry is provided."""


class SEGitLabPackageRegistryInvalidKind(SEInvalidGitLabPackageRegistryException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEGitLabPackageRegistryInvalidPackage(SEInvalidGitLabPackageRegistryException):
    """Exception raised when an invalid ``package`` is provided."""
