from __future__ import annotations

# First-party imports
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackError


class SEWorkflowPackCheckError(SEWorkflowPackError):
    """Base class for every error raised while checking a workflow pack."""


class SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError):
    """Raised when a pack needs a headless mode that its AI coding tool lacks."""


class SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError):
    """Raised when a pack names a provider, an AI coding tool or a model."""
