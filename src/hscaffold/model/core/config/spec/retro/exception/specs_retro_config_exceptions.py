from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidSpecsRetroConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``specs.retro``."""


class SESpecsRetroConfigInvalidFolder(SEInvalidSpecsRetroConfigException):
    """Raised when ``specs.retro.folder`` is not a relative path inside the repository."""


class SESpecsRetroConfigInvalidGate(SEInvalidSpecsRetroConfigException):
    """Raised when ``specs.retro.gate`` is not a boolean."""
