from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentRouteException(SEInvalidModelException):
    """Exception raised when an invalid AgentRoute is provided."""


class SEAgentRouteInvalidKind(SEInvalidAgentRouteException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEAgentRouteInvalidTool(SEInvalidAgentRouteException):
    """Exception raised when an invalid ``tool`` is provided."""
