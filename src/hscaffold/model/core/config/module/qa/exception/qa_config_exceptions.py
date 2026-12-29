from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidQaConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``qa``."""


class SEQaConfigInvalidBuildEnvironment(SEInvalidQaConfigException):
    """Raised when ``qa.build-environment`` is not a command given as a list of arguments."""
