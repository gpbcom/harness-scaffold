from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEScratchError(SEError):
    """Base class for every error raised while keeping the scratch folder of a run."""


class SEScratchFolderError(SEScratchError):
    """Raised when the scratch folder cannot be made."""
