from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCarryPreviewException(SEInvalidModelException):
    """Exception raised when an invalid CarryPreview is provided."""


class SECarryPreviewDuplicateTicket(SEInvalidCarryPreviewException):
    """Exception raised when a preview holds two entries for one ticket."""


class SECarryPreviewInvalidCardsChecked(SEInvalidCarryPreviewException):
    """Exception raised when an invalid ``cards_checked`` is provided."""


class SECarryPreviewInvalidLiveRuns(SEInvalidCarryPreviewException):
    """Exception raised when an invalid ``live_runs`` is provided."""


class SECarryPreviewInvalidPullRequestsChecked(SEInvalidCarryPreviewException):
    """Exception raised when an invalid ``pull_requests_checked`` is provided."""


class SECarryPreviewInvalidTickets(SEInvalidCarryPreviewException):
    """Exception raised when an invalid ``tickets`` is provided."""
