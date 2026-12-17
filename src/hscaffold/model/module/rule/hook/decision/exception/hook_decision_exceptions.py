from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookDecisionException(SEInvalidModelException):
    """Exception raised when an invalid HookDecision is provided."""


class SEHookDecisionInvalidMessages(SEInvalidHookDecisionException):
    """Exception raised when an invalid ``messages`` is provided."""


class SEHookDecisionInvalidVerdict(SEInvalidHookDecisionException):
    """Exception raised when an invalid ``verdict`` is provided."""
