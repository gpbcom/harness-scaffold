from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEWorkflowPackError(SEError):
    """Base class for every error raised while reading or running a workflow pack."""


class SEWorkflowPackEngineExcluded(SEWorkflowPackError):
    """Raised when a pack's engine range excludes the running engine."""


class SEWorkflowPackInvalid(SEWorkflowPackError):
    """Raised when the data of a pack fails the ``WorkflowPack`` schema."""


class SEWorkflowPackMissing(SEWorkflowPackError):
    """Raised when there is no pack of the name asked for."""


class SEWorkflowPackStepKindUnknown(SEWorkflowPackError):
    """Raised when a step names a kind the registry lacks."""


class SEWorkflowPackStepUnperformed(SEWorkflowPackError):
    """Raised when a run has no performer for a kind of its pack."""


class SEWorkflowPackUnreadable(SEWorkflowPackError):
    """Raised when a pack's file cannot be read or is not YAML."""
