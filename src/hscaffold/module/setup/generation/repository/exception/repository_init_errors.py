from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SERepositoryInitError(SEError):
    """Base class for every error raised while initialising the Git repository.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an initialisation failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SERepositoryInitGitFailed(SERepositoryInitError):
    """Raised when Git is missing or fails to initialise the repository.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
