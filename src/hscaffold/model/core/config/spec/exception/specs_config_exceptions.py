from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidSpecsConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``specs``."""


class SESpecsConfigInvalidChangeFormat(SEInvalidSpecsConfigException):
    """Raised when ``specs.change-format`` is neither ``in-place`` nor ``delta``."""


class SESpecsConfigInvalidOwners(SEInvalidSpecsConfigException):
    """Raised when ``specs.owners`` is not a mapping of code folders to feature or technical owners."""


class SESpecsConfigInvalidRetro(SEInvalidSpecsConfigException):
    """Raised when ``specs.retro`` is not a mapping."""
