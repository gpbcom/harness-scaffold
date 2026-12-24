from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidActivityScreenException(SEInvalidModelException):
    """Exception raised when an invalid ActivityScreen is provided."""


class SEActivityScreenDuplicatePerson(SEInvalidActivityScreenException):
    """Exception raised when two blocks share a ``person_id``."""


class SEActivityScreenInvalidApprovals(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``approvals`` is provided."""


class SEActivityScreenInvalidDataAge(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``data_age_s`` is provided."""


class SEActivityScreenInvalidHostUnread(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``host_unread`` is provided."""


class SEActivityScreenInvalidMayStart(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``may_start`` is provided."""


class SEActivityScreenInvalidPeople(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``people`` is provided."""


class SEActivityScreenInvalidProject(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``project`` is provided."""


class SEActivityScreenInvalidSource(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``source`` is provided."""


class SEActivityScreenInvalidTool(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``tool`` is provided."""


class SEActivityScreenInvalidToolUnread(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``tool_unread`` is provided."""


class SEActivityScreenInvalidUnknown(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``unknown`` is provided."""


class SEActivityScreenInvalidWarnings(SEInvalidActivityScreenException):
    """Exception raised when an invalid ``warnings`` is provided."""
