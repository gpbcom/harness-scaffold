from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEInferenceError(SEAdoptionError):
    """Base class for every error raised while inferring the code conventions of a project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an inference failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInferenceAnswerUnreadableError(SEInferenceError):
    """Raised when the answer of the agent is not structured data.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable answer, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInferenceFolderChangedError(SEInferenceError):
    """Raised when the project folder changed while the agent only had to read it.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a changed folder, ``ExitCode.FAILURE``.
        changed (List[str]): The relative paths that changed.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

    def __init__(self, changed: Sequence[str], cause: str, action: str) -> None:
        """Create the error from the changed paths, its cause and its action.

        Args:
            changed (Sequence[str]): The relative paths that changed.
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        super().__init__(cause, action)
        self.changed: List[str] = list(changed)


class SEInferenceToolRefusedError(SEInferenceError):
    """Raised when the request to the agent holds a tool that is not read-only.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused tool, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
