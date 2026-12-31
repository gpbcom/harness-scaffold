from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScheduleGuideException(SEInvalidModelException):
    """Exception raised when an invalid ScheduleGuide is provided."""


class SEScheduleGuideInvalidAlwaysAllow(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``always_allow`` is provided."""


class SEScheduleGuideInvalidDisplayName(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``display_name`` is provided."""


class SEScheduleGuideInvalidFolder(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``folder`` is provided."""


class SEScheduleGuideInvalidPermissions(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``permissions`` is provided."""


class SEScheduleGuideInvalidPrompt(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``prompt`` is provided."""


class SEScheduleGuideInvalidSchedule(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``schedule`` is provided."""


class SEScheduleGuideInvalidScheduler(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``scheduler`` is provided."""


class SEScheduleGuideInvalidSteps(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``steps`` is provided."""


class SEScheduleGuideInvalidTaskName(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``task_name`` is provided."""


class SEScheduleGuideInvalidTool(SEInvalidScheduleGuideException):
    """Exception raised when an invalid ``tool`` is provided."""
