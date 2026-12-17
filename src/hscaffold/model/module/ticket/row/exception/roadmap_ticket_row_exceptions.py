from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRoadmapTicketRowException(SEInvalidModelException):
    """Exception raised when an invalid RoadmapTicketRow is provided."""


class SERoadmapTicketRowInvalidDelivers(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``delivers`` is provided."""


class SERoadmapTicketRowInvalidDoneWhen(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``done_when`` is provided."""


class SERoadmapTicketRowInvalidEpic(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``epic`` is provided."""


class SERoadmapTicketRowInvalidId(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``id`` is provided."""


class SERoadmapTicketRowInvalidPhasePage(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``phase_page`` is provided."""


class SERoadmapTicketRowInvalidPhaseTitle(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``phase_title`` is provided."""


class SERoadmapTicketRowInvalidPrerequisites(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``prerequisites`` is provided."""


class SERoadmapTicketRowInvalidSprint(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``sprint`` is provided."""


class SERoadmapTicketRowInvalidTitle(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``title`` is provided."""


class SERoadmapTicketRowInvalidWhere(SEInvalidRoadmapTicketRowException):
    """Exception raised when an invalid ``where`` is provided."""
