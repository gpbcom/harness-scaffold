from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentKindTableException(SEInvalidModelException):
    """Exception raised when an invalid AgentKindTable is provided."""


class SEAgentKindTableInvalidEntry(SEInvalidAgentKindTableException):
    """Exception raised when an invalid entry is provided."""


class SEAgentKindTableMissingEntry(SEInvalidAgentKindTableException):
    """Exception raised when the entry of a kind that is not set is asked for."""
