from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEAgentKindError(SEError):
    """Base class for every error raised while reading the catalogue of the agent kinds."""


class SEAgentKindCatalogUnreadable(SEAgentKindError):
    """Raised when the catalogue of the agent kinds cannot be read or is not valid."""
