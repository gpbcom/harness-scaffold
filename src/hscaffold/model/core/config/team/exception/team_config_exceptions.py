from __future__ import annotations

# Standard library imports
from typing import Tuple, Union

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidTeamConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``team``.

    Attributes:
        location (Tuple[Union[str, int], ...]): The path of the refused value from the root of harness.yaml.
    """

    def __init__(self, cause: str, action: str, location: Tuple[Union[str, int], ...] = ()) -> None:
        """Create one exception from its cause, its action and the location of the refused value.

        Args:
            cause (str): One sentence that names what went wrong.
            action (str): One sentence that says what to do next.
            location (Tuple[Union[str, int], ...]): The path of the refused value from the root of harness.yaml.
        """
        self.location = location
        super().__init__(cause, action)


class SETeamConfigDuplicatePerson(SEInvalidTeamConfigException):
    """Raised when two people share an id or a git account."""


class SETeamConfigInvalidApprovers(SEInvalidTeamConfigException):
    """Raised when ``team.approvers`` is invalid."""


class SETeamConfigInvalidPeople(SEInvalidTeamConfigException):
    """Raised when ``team.people`` is not a non-empty list of valid people."""


class SETeamConfigInvalidRoles(SEInvalidTeamConfigException):
    """Raised when ``team.roles`` is not a non-empty list of valid roles with distinct names."""


class SETeamConfigUnknownRole(SEInvalidTeamConfigException):
    """Raised when a person or an approval kind names a role that ``team.roles`` does not define."""
