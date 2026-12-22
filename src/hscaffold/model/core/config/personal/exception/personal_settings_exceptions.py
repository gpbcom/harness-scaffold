from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the personal settings."""


class SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException):
    """Raised when ``team`` is neither a mapping, ``None`` nor a PersonalTeam."""
