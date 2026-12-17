from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidModulesConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``modules``."""


class SEModulesConfigInvalidFlag(SEInvalidModulesConfigException):
    """Raised when a flag of ``modules`` is neither true nor false."""
