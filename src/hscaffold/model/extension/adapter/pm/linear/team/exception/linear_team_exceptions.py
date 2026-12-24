from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.label.holder.exception import SEInvalidLinearLabelHolderException


class SEInvalidLinearTeamException(SEInvalidLinearLabelHolderException):
    """Exception raised when an invalid LinearTeam is provided."""


class SELinearTeamInvalidId(SEInvalidLinearTeamException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearTeamInvalidKey(SEInvalidLinearTeamException):
    """Exception raised when an invalid ``key`` is provided."""


class SELinearTeamInvalidName(SEInvalidLinearTeamException):
    """Exception raised when an invalid ``name`` is provided."""


class SELinearTeamInvalidStates(SEInvalidLinearTeamException):
    """Exception raised when an invalid ``states`` is provided."""
