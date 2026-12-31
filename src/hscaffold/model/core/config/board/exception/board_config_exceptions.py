from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidBoardConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``board``."""


class SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException):
    """Raised when ``board.close-done`` is invalid."""


class SEBoardConfigInvalidWatch(SEInvalidBoardConfigException):
    """Raised when ``board.watch`` is not a mapping."""
