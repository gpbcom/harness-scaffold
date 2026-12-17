from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardItemException(SEInvalidModelException):
    """Exception raised when an invalid BoardItem is provided."""


class SEBoardItemInvalidAssignee(SEInvalidBoardItemException):
    """Exception raised when an invalid ``assignee`` is provided."""


class SEBoardItemInvalidBlockedBy(SEInvalidBoardItemException):
    """Exception raised when an invalid ``blocked_by`` is provided."""


class SEBoardItemInvalidClosed(SEInvalidBoardItemException):
    """Exception raised when an invalid ``closed`` is provided."""


class SEBoardItemInvalidColumn(SEInvalidBoardItemException):
    """Exception raised when an invalid ``column`` is provided."""


class SEBoardItemInvalidKind(SEInvalidBoardItemException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEBoardItemInvalidLabels(SEInvalidBoardItemException):
    """Exception raised when an invalid ``labels`` is provided."""


class SEBoardItemInvalidMilestone(SEInvalidBoardItemException):
    """Exception raised when an invalid ``milestone`` is provided."""


class SEBoardItemInvalidParent(SEInvalidBoardItemException):
    """Exception raised when an invalid ``parent`` is provided."""


class SEBoardItemInvalidPullRequest(SEInvalidBoardItemException):
    """Exception raised when an invalid ``pull_request`` is provided."""


class SEBoardItemInvalidRoadmapId(SEInvalidBoardItemException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEBoardItemInvalidTitle(SEInvalidBoardItemException):
    """Exception raised when an invalid ``title`` is provided."""


class SEBoardItemInvalidToolId(SEInvalidBoardItemException):
    """Exception raised when an invalid ``tool_id`` is provided."""


class SEBoardItemInvalidUrl(SEInvalidBoardItemException):
    """Exception raised when an invalid ``url`` is provided."""
