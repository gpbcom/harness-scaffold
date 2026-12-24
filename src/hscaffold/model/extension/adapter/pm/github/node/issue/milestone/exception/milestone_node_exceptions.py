from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMilestoneNodeException(SEInvalidModelException):
    """Exception raised when an invalid MilestoneNode is provided."""


class SEMilestoneNodeInvalidId(SEInvalidMilestoneNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEMilestoneNodeInvalidNumber(SEInvalidMilestoneNodeException):
    """Exception raised when an invalid ``number`` is provided."""


class SEMilestoneNodeInvalidTitle(SEInvalidMilestoneNodeException):
    """Exception raised when an invalid ``title`` is provided."""
