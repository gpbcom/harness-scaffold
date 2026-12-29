from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentKindEntryException(SEInvalidModelException):
    """Exception raised when an invalid AgentKindEntry is provided."""


class SEAgentKindEntryInvalidTier(SEInvalidAgentKindEntryException):
    """Exception raised when an invalid ``tier`` is provided."""


class SEAgentKindEntryInvalidTimeout(SEInvalidAgentKindEntryException):
    """Exception raised when an invalid ``timeout_s`` is provided."""


class SEAgentKindEntryInvalidTools(SEInvalidAgentKindEntryException):
    """Exception raised when an invalid ``tools`` is provided."""
