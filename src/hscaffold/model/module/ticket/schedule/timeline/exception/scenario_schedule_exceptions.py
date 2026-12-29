from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScenarioScheduleException(SEInvalidModelException):
    """Exception raised when an invalid ScenarioSchedule is provided."""


class SEScenarioScheduleInvalidEndsH(SEInvalidScenarioScheduleException):
    """Exception raised when an invalid ``ends_h`` is provided."""


class SEScenarioScheduleInvalidLanes(SEInvalidScenarioScheduleException):
    """Exception raised when an invalid ``lanes`` is provided."""


class SEScenarioScheduleInvalidName(SEInvalidScenarioScheduleException):
    """Exception raised when an invalid ``name`` is provided."""


class SEScenarioScheduleInvalidReviewFactor(SEInvalidScenarioScheduleException):
    """Exception raised when an invalid ``review_factor`` is provided."""


class SEScenarioScheduleInvalidStartsH(SEInvalidScenarioScheduleException):
    """Exception raised when an invalid ``starts_h`` is provided."""


class SEScenarioScheduleTicketsDiffer(SEInvalidScenarioScheduleException):
    """Exception raised when the starts and the ends of a schedule do not match."""
