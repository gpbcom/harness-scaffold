from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEFixedCommandError(SEError):
    """Base class for every failure to run a fixed command."""


class SEFixedCommandUnstartable(SEFixedCommandError):
    """Raised when a fixed command cannot be started."""
