from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SESandboxError(SEError):
    """Base class for every error raised while reading the sandbox policy of an agent run."""


class SESandboxCatalogUnreadable(SESandboxError):
    """Raised when the ``sandbox`` section of ``app.yaml`` cannot be read or is invalid."""


class SESandboxConfigUnreadable(SESandboxError):
    """Raised when the ``harness.yaml`` of the project cannot be read or is invalid."""
