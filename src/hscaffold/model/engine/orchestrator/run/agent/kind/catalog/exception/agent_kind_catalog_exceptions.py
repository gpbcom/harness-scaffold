from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentKindCatalogException(SEInvalidModelException):
    """Exception raised when an invalid AgentKindCatalog is provided."""


class SEAgentKindCatalogInvalidKinds(SEInvalidAgentKindCatalogException):
    """Exception raised when invalid ``kinds`` are provided."""


class SEAgentKindCatalogMissingKind(SEInvalidAgentKindCatalogException):
    """Exception raised when an agent kind has no entry."""


class SEAgentKindCatalogUnknownKind(SEInvalidAgentKindCatalogException):
    """Exception raised when a key of ``kinds`` is no agent kind."""
