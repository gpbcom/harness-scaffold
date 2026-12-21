from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidPipelineImageException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating an image of ``git.pipeline`` in harness.yaml."""


class SEPipelineImageInvalidContext(SEInvalidPipelineImageException):
    """Raised when the ``context`` of a pipeline image is invalid."""


class SEPipelineImageInvalidFile(SEInvalidPipelineImageException):
    """Raised when the ``file`` of a pipeline image is invalid."""


class SEPipelineImageInvalidName(SEInvalidPipelineImageException):
    """Raised when the ``name`` of a pipeline image is invalid."""
