from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentCallException(SEInvalidModelException):
    """Exception raised when an invalid AgentCall is provided."""


class SEAgentCallEndedBeforeStarted(SEInvalidAgentCallException):
    """Exception raised when ``ended`` is earlier than ``started``."""


class SEAgentCallInvalidAgent(SEInvalidAgentCallException):
    """Exception raised when an invalid ``agent`` is provided."""


class SEAgentCallInvalidCallId(SEInvalidAgentCallException):
    """Exception raised when an invalid ``call_id`` is provided."""


class SEAgentCallInvalidEnded(SEInvalidAgentCallException):
    """Exception raised when an invalid ``ended`` is provided."""


class SEAgentCallInvalidStarted(SEInvalidAgentCallException):
    """Exception raised when an invalid ``started`` is provided."""


class SEAgentCallInvalidTask(SEInvalidAgentCallException):
    """Exception raised when an invalid ``task`` is provided."""


class SEAgentCallInvalidTokens(SEInvalidAgentCallException):
    """Exception raised when an invalid ``tokens`` is provided."""
