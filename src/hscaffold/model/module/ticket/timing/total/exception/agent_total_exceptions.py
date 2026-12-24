from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentTotalException(SEInvalidModelException):
    """Exception raised when an invalid AgentTotal is provided."""


class SEAgentTotalInvalidAgent(SEInvalidAgentTotalException):
    """Exception raised when an invalid ``agent`` is provided."""


class SEAgentTotalInvalidCalls(SEInvalidAgentTotalException):
    """Exception raised when an invalid ``calls`` is provided."""


class SEAgentTotalInvalidDurationS(SEInvalidAgentTotalException):
    """Exception raised when an invalid ``duration_s`` is provided."""


class SEAgentTotalInvalidTokens(SEInvalidAgentTotalException):
    """Exception raised when an invalid ``tokens`` is provided."""
