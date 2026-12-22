from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardRecordException(SEInvalidModelException):
    """Exception raised when an invalid BoardRecord is provided."""


class SEBoardRecordBlockedByMismatch(SEInvalidBoardRecordException):
    """Exception raised when ``blocked_by`` is set on an item that is not a ticket."""


class SEBoardRecordInvalidBlockedBy(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``blocked_by`` is provided."""


class SEBoardRecordInvalidKind(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEBoardRecordInvalidMilestone(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``milestone`` is provided."""


class SEBoardRecordInvalidParent(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``parent`` is provided."""


class SEBoardRecordInvalidRoadmapId(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEBoardRecordInvalidTitle(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``title`` is provided."""


class SEBoardRecordInvalidToolId(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``tool_id`` is provided."""


class SEBoardRecordInvalidUrl(SEInvalidBoardRecordException):
    """Exception raised when an invalid ``url`` is provided."""


class SEBoardRecordKindMismatch(SEInvalidBoardRecordException):
    """Exception raised when the ``kind`` does not match the prefix of the ``roadmap_id``."""


class SEBoardRecordParentMismatch(SEInvalidBoardRecordException):
    """Exception raised when the ``parent`` is not of the kind above the item."""
