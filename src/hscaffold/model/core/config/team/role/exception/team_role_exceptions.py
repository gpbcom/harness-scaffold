from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidTeamRoleException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``team.roles``."""


class SETeamRoleInvalidDescription(SEInvalidTeamRoleException):
    """Raised when ``description`` of a role is not one non-empty line."""


class SETeamRoleInvalidName(SEInvalidTeamRoleException):
    """Raised when ``name`` of a role is not lower-case letters, digits and hyphens."""


class SETeamRoleInvalidTakeOver(SEInvalidTeamRoleException):
    """Raised when ``take-over`` of a role is not a boolean."""
