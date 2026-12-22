from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidTeamApproversException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``team.approvers``."""


class SETeamApproversInvalidPlan(SEInvalidTeamApproversException):
    """Raised when ``team.approvers.plan`` is not a non-empty list of distinct role names."""


class SETeamApproversInvalidPush(SEInvalidTeamApproversException):
    """Raised when ``team.approvers.push`` is not a non-empty list of distinct role names."""


class SETeamApproversInvalidRelease(SEInvalidTeamApproversException):
    """Raised when ``team.approvers.release`` is not a non-empty list of distinct role names."""
