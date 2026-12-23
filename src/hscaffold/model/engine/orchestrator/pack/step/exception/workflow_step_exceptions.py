from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWorkflowStepException(SEInvalidModelException):
    """Base class of every exception raised while validating a step of a workflow pack."""


class SEWorkflowStepFieldMisplaced(SEInvalidWorkflowStepException):
    """Raised when a step that runs no agent holds a field of an agent step."""


class SEWorkflowStepInvalidAgentKind(SEInvalidWorkflowStepException):
    """Raised when the ``agent-kind`` of a workflow step is invalid."""


class SEWorkflowStepInvalidCapabilities(SEInvalidWorkflowStepException):
    """Raised when the ``capabilities`` of a workflow step is invalid."""


class SEWorkflowStepInvalidKind(SEInvalidWorkflowStepException):
    """Raised when the ``kind`` of a workflow step is invalid."""


class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException):
    """Exception raised when an invalid ``lenses`` is provided."""


class SEWorkflowStepInvalidMaxAgents(SEInvalidWorkflowStepException):
    """Raised when the ``max-agents`` of a workflow step is invalid."""


class SEWorkflowStepInvalidMaxTurns(SEInvalidWorkflowStepException):
    """Raised when the ``max-turns`` of a workflow step is invalid."""


class SEWorkflowStepInvalidName(SEInvalidWorkflowStepException):
    """Raised when the ``name`` of a workflow step is invalid."""


class SEWorkflowStepInvalidReasoning(SEInvalidWorkflowStepException):
    """Raised when the ``reasoning`` of a workflow step is invalid."""


class SEWorkflowStepInvalidRounds(SEInvalidWorkflowStepException):
    """Raised when the ``rounds`` of a workflow step is invalid."""


class SEWorkflowStepInvalidTestsFirst(SEInvalidWorkflowStepException):
    """Raised when the ``tests-first`` of a workflow step is invalid."""


class SEWorkflowStepInvalidTier(SEInvalidWorkflowStepException):
    """Raised when the ``tier`` of a workflow step is invalid."""


class SEWorkflowStepInvalidTimeout(SEInvalidWorkflowStepException):
    """Raised when the ``timeout-s`` of a workflow step is invalid."""


class SEWorkflowStepInvalidTools(SEInvalidWorkflowStepException):
    """Raised when the ``tools`` of a workflow step is invalid."""
