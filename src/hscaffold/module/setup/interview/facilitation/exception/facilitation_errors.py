from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEFacilitationError(SEError):
    """Base class for every error raised while facilitating the requirements interview.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a facilitation failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEFacilitationAgentFailed(SEFacilitationError):
    """Raised when an agent of the panel or of a technique fails or gives no readable proposals.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEFacilitationTopicUnknown(SEFacilitationError):
    """Raised when the topic asked for is not in the record.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown topic, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
