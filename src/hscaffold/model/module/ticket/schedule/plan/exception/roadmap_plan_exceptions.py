from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRoadmapPlanException(SEInvalidModelException):
    """Exception raised when an invalid RoadmapPlan is provided."""


class SERoadmapPlanInvalidAreas(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``areas`` is provided."""


class SERoadmapPlanInvalidAsOf(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``as_of`` is provided."""


class SERoadmapPlanInvalidCalendar(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``calendar`` is provided."""


class SERoadmapPlanInvalidGraph(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``graph`` is provided."""


class SERoadmapPlanInvalidPhases(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``phases`` is provided."""


class SERoadmapPlanInvalidRanksH(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``ranks_h`` is provided."""


class SERoadmapPlanInvalidRows(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``rows`` is provided."""


class SERoadmapPlanInvalidSchedules(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``schedules`` is provided."""


class SERoadmapPlanInvalidTickets(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid list of ticket ids is provided."""


class SERoadmapPlanInvalidUnlocked(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``unlocked`` is provided."""


class SERoadmapPlanInvalidWaves(SEInvalidRoadmapPlanException):
    """Exception raised when an invalid ``waves`` is provided."""


class SERoadmapPlanUnknownTicket(SEInvalidRoadmapPlanException):
    """Exception raised when a plan names a ticket its graph does not hold."""
