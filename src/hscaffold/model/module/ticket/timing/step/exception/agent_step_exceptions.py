from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentStepException(SEInvalidModelException):
    """Exception raised when an invalid AgentStep is provided."""


class SEAgentStepInvalidAgent(SEInvalidAgentStepException):
    """Exception raised when an invalid ``agent`` is provided."""


class SEAgentStepInvalidCallId(SEInvalidAgentStepException):
    """Exception raised when an invalid ``call_id`` is provided."""


class SEAgentStepInvalidModel(SEInvalidAgentStepException):
    """Exception raised when an invalid ``model`` is provided."""


class SEAgentStepInvalidProvider(SEInvalidAgentStepException):
    """Exception raised when an invalid ``provider`` is provided."""


class SEAgentStepInvalidReasoning(SEInvalidAgentStepException):
    """Exception raised when an invalid ``reasoning`` is provided."""


class SEAgentStepInvalidTask(SEInvalidAgentStepException):
    """Exception raised when an invalid ``task`` is provided."""


class SEAgentStepInvalidTurns(SEInvalidAgentStepException):
    """Exception raised when an invalid ``turns`` is provided."""
