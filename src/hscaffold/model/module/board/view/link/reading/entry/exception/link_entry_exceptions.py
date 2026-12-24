from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinkEntryException(SEInvalidModelException):
    """Exception raised when an invalid LinkEntry is provided."""


class SELinkEntryInvalidLink(SEInvalidLinkEntryException):
    """Exception raised when an invalid ``link`` is provided."""


class SELinkEntryInvalidRoadmapId(SEInvalidLinkEntryException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""
