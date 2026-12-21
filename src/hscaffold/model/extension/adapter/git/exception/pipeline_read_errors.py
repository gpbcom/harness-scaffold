from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEPipelineReadError(SEError):
    """Base class for every error raised while reading a CI file."""


class SEPipelineReadUnparsableError(SEPipelineReadError):
    """Raised when the CI file is no valid YAML or not of its host's shape."""


class SEPipelineReadUnreadableError(SEPipelineReadError):
    """Raised when the CI file cannot be read."""
