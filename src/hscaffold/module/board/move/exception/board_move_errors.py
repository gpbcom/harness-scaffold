from __future__ import annotations

# First-party imports
from hscaffold.module.board.exception import SEBoardError


class SEBoardMoveError(SEBoardError):
    """Base class for every error raised while moving a card of the board."""


class SEBoardMoveCacheUnwritable(SEBoardMoveError):
    """Raised when the board cache cannot be written."""


class SEBoardMovePaceInvalid(SEBoardMoveError):
    """Raised when a write pace is not a whole number of writes per minute of at least one."""
