from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidPersonalTeamException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the personal ``team`` section."""


class SEPersonalTeamInvalidMe(SEInvalidPersonalTeamException):
    """Raised when ``team.me`` is invalid."""
