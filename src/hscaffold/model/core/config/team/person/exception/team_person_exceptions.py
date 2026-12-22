from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidTeamPersonException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``team.people``."""


class SETeamPersonInvalidActive(SEInvalidTeamPersonException):
    """Raised when ``active`` of a person is not a boolean."""


class SETeamPersonInvalidEmail(SEInvalidTeamPersonException):
    """Raised when ``email`` of a person is empty or holds no ``@``."""


class SETeamPersonInvalidGitAccount(SEInvalidTeamPersonException):
    """Raised when ``git-account`` of a person is not a non-empty string."""


class SETeamPersonInvalidId(SEInvalidTeamPersonException):
    """Raised when ``id`` of a person is not lower-case letters, digits and hyphens."""


class SETeamPersonInvalidName(SEInvalidTeamPersonException):
    """Raised when ``name`` of a person is not a non-empty string."""


class SETeamPersonInvalidPmAccount(SEInvalidTeamPersonException):
    """Raised when ``pm-account`` of a person is not a non-empty string."""


class SETeamPersonInvalidRoles(SEInvalidTeamPersonException):
    """Raised when ``roles`` of a person is not a list of distinct role names with at least one."""
