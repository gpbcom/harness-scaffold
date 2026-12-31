from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidBoardWatchConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``board.watch``."""


class SEBoardWatchConfigInvalidMaxComments(SEInvalidBoardWatchConfigException):
    """Raised when ``board.watch.max-comments`` is invalid."""


class SEBoardWatchConfigInvalidMaxFiles(SEInvalidBoardWatchConfigException):
    """Raised when ``board.watch.max-files`` is invalid."""


class SEBoardWatchConfigInvalidMaxLines(SEInvalidBoardWatchConfigException):
    """Raised when ``board.watch.max-lines`` is invalid."""


class SEBoardWatchConfigInvalidReviewBots(SEInvalidBoardWatchConfigException):
    """Raised when ``board.watch.review-bots`` is invalid."""
