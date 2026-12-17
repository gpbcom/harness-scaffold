from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidAiToolConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating an entry of ``ai-tools``."""


class SEAiToolConfigInvalidId(SEInvalidAiToolConfigException):
    """Raised when ``ai-tools.id`` is invalid."""


class SEAiToolConfigInvalidScope(SEInvalidAiToolConfigException):
    """Raised when ``ai-tools.scope`` is invalid."""
