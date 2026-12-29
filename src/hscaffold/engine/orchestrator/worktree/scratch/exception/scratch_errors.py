from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Sequence

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEScratchError(SEError):
    """Base class for every error raised while a one-off call prepares, verifies or disposes of its throwaway area.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed throwaway area, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAgentWriteRefused(SEScratchError):
    """Raised when a read-only agent changed its throwaway area.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused write, ``ExitCode.FAILURE``.
        paths (List[str]): The relative POSIX paths that changed, in sorted order.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

    def __init__(self, paths: Sequence[str], cause: str, action: str) -> None:
        """Create the error from the changed paths, its cause and its action.

        Args:
            paths (Sequence[str]): The relative POSIX paths that changed, in sorted order.
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        super().__init__(cause, action)
        self.paths: List[str] = list(paths)


class SEScratchFolderOutsideError(SEScratchError):
    """Raised when the folder named for the agent is not inside the project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a folder outside the project, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScratchUnavailableError(SEScratchError):
    """Raised when the throwaway area cannot be made, or is verified before it is prepared.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unavailable area, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
