from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidProjectConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the project section of harness.yaml."""


class SEProjectConfigInvalidDescription(SEInvalidProjectConfigException):
    """Raised when the ``project.description`` of harness.yaml is invalid."""


class SEProjectConfigInvalidName(SEInvalidProjectConfigException):
    """Raised when the ``project.name`` of harness.yaml is invalid."""
