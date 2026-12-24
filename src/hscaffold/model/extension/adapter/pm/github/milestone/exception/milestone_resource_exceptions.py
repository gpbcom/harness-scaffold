from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMilestoneResourceException(SEInvalidModelException):
    """Exception raised when an invalid MilestoneResource is provided."""


class SEMilestoneResourceInvalidNodeId(SEInvalidMilestoneResourceException):
    """Exception raised when an invalid ``node_id`` is provided."""


class SEMilestoneResourceInvalidNumber(SEInvalidMilestoneResourceException):
    """Exception raised when an invalid ``number`` is provided."""


class SEMilestoneResourceInvalidState(SEInvalidMilestoneResourceException):
    """Exception raised when an invalid ``state`` is provided."""


class SEMilestoneResourceInvalidTitle(SEInvalidMilestoneResourceException):
    """Exception raised when an invalid ``title`` is provided."""
