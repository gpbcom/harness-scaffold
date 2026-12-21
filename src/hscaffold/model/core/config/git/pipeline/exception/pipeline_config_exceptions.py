from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidPipelineConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the pipeline section of harness.yaml."""


class SEPipelineConfigInvalidApiDocuments(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.api-documents`` of harness.yaml is invalid."""


class SEPipelineConfigInvalidFrontEnds(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.front-ends`` of harness.yaml is invalid."""


class SEPipelineConfigInvalidImages(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.images`` of harness.yaml is invalid."""


class SEPipelineConfigInvalidPlaywrightCommand(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.playwright-command`` of harness.yaml is invalid."""


class SEPipelineConfigInvalidScanCommand(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.scan-command`` of harness.yaml is invalid."""


class SEPipelineConfigInvalidSignCommand(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.sign-command`` of harness.yaml is invalid."""


class SEPipelineConfigInvalidStackFiles(SEInvalidPipelineConfigException):
    """Raised when the ``git.pipeline.stack-files`` of harness.yaml is invalid."""


class SEPipelineConfigNoImage(SEInvalidPipelineConfigException):
    """Raised when a sign or scan command of ``git.pipeline`` has no image to act on."""


class SEPipelineConfigNoPlaywright(SEInvalidPipelineConfigException):
    """Raised when the front ends and the Playwright command of ``git.pipeline`` do not come together."""
