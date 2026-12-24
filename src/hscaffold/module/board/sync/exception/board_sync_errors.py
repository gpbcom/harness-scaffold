from __future__ import annotations

# First-party imports
from hscaffold.module.board.exception import SEBoardError


class SEBoardSyncError(SEBoardError):
    """Base class for every error raised by ``hscaffold board sync``."""


class SEBoardSyncToolFailed(SEBoardSyncError):
    """Raised when the project-management tool cannot be read, so no card is moved."""
