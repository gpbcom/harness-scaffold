from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSandboxHostCatalogException(SEInvalidModelException):
    """Exception raised when an invalid SandboxHostCatalog is provided."""


class SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException):
    """Exception raised when an invalid ``git_hosts`` is provided."""
