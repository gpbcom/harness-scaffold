from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentOutputException(SEInvalidModelException):
    """Exception raised when an invalid AgentOutput is provided."""


class SEAgentOutputInvalidResult(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``result`` is provided."""


class SEAgentOutputInvalidText(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``text`` is provided."""


class SEAgentOutputInvalidTokens(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``tokens`` is provided."""
