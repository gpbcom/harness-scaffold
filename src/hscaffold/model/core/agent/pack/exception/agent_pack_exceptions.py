from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentPackException(SEInvalidModelException):
    """Exception raised when an invalid AgentPack is provided."""


class SEAgentPackDuplicateKind(SEInvalidAgentPackException):
    """Exception raised when two definitions of a pack are of one kind."""


class SEAgentPackInvalidAgents(SEInvalidAgentPackException):
    """Exception raised when an invalid ``agents`` is provided."""


class SEAgentPackInvalidName(SEInvalidAgentPackException):
    """Exception raised when an invalid ``name`` is provided."""
