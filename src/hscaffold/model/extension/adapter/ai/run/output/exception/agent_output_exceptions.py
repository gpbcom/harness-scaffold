from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentOutputException(SEInvalidModelException):
    """Exception raised when an invalid AgentOutput is provided."""


class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``cost_usd`` is provided."""


class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``rate_limited`` is provided."""


class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``refusals`` is provided."""


class SEAgentOutputInvalidResult(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``result`` is provided."""


class SEAgentOutputInvalidText(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``text`` is provided."""


class SEAgentOutputInvalidTokens(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``tokens`` is provided."""


class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException):
    """Exception raised when an invalid ``tool_calls`` is provided."""
