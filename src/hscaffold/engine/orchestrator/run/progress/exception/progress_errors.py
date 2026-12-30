from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEProgressError(SEError):
    """Base class for every error raised while reporting the progress of a run."""


class SEProgressSourceError(SEProgressError):
    """Raised when the journal of a run cannot be read for the report."""


class SEProgressWatchError(SEProgressError):
    """Base class for every error raised while watching runs."""


class SEProgressWatchInvalid(SEProgressWatchError):
    """Raised when the watch is given reporters and sources that do not match."""
