from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidActivityPersonBlockException(SEInvalidModelException):
    """Exception raised when an invalid ActivityPersonBlock is provided."""


class SEActivityPersonBlockDuplicateTicket(SEInvalidActivityPersonBlockException):
    """Exception raised when two tickets share a ``roadmap_id``."""


class SEActivityPersonBlockInvalidName(SEInvalidActivityPersonBlockException):
    """Exception raised when an invalid ``name`` is provided."""


class SEActivityPersonBlockInvalidPersonId(SEInvalidActivityPersonBlockException):
    """Exception raised when an invalid ``person_id`` is provided."""


class SEActivityPersonBlockInvalidRoles(SEInvalidActivityPersonBlockException):
    """Exception raised when an invalid ``roles`` is provided."""


class SEActivityPersonBlockInvalidTickets(SEInvalidActivityPersonBlockException):
    """Exception raised when an invalid ``tickets`` is provided."""
