from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEReviewError(SEAdoptionError):
    """Base class for every error raised while reviewing the proposed rules.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a review failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReviewFileError(SEReviewError):
    """Raised when the review file is unreadable or invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a bad review file, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
