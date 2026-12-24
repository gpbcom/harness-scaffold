from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardScreenException(SEInvalidModelException):
    """Exception raised when an invalid BoardScreen is provided."""


class SEBoardScreenDuplicatePhase(SEInvalidBoardScreenException):
    """Exception raised when two phases share a ``roadmap_id``."""


class SEBoardScreenInvalidAdvice(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``advice`` is provided."""


class SEBoardScreenInvalidDataAge(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``data_age_s`` is provided."""


class SEBoardScreenInvalidPhases(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``phases`` is provided."""


class SEBoardScreenInvalidProject(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``project`` is provided."""


class SEBoardScreenInvalidSource(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``source`` is provided."""


class SEBoardScreenInvalidTool(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``tool`` is provided."""


class SEBoardScreenInvalidToolUnread(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``tool_unread`` is provided."""


class SEBoardScreenInvalidWarnings(SEInvalidBoardScreenException):
    """Exception raised when an invalid ``warnings`` is provided."""
