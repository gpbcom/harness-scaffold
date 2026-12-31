from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOrchestratorNotifyConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``orchestrator.notify``."""


class SEOrchestratorNotifyConfigInvalidSection(SEInvalidOrchestratorNotifyConfigException):
    """Raised when ``orchestrator.notify`` is not a mapping."""


class SEOrchestratorNotifyConfigInvalidSinks(SEInvalidOrchestratorNotifyConfigException):
    """Raised when ``orchestrator.notify.sinks`` is not a non-empty list."""
