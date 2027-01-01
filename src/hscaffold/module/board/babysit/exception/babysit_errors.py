from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.watch.exception import SEWatchError


class SEBabysitError(SEWatchError):
    """Base class for every error raised while babysitting a pull request.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEBabysitAnswerFailed(SEBabysitError):
    """Raised when a review comment cannot be answered.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEBabysitBranchMoved(SEBabysitError):
    """Raised when the branch of the pull request has moved since the round read it.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEBabysitPullRequestClosed(SEBabysitError):
    """Raised when the pull request is merged or closed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEBabysitPushFailed(SEBabysitError):
    """Raised when the fix of a round cannot be committed and pushed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
