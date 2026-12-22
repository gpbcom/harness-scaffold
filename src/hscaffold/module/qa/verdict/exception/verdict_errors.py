from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError


class SEVerdictError(SEQaError):
    """Base class for every error raised while judging the scripts of a release.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a verdict failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEVerdictInputMissing(SEVerdictError):
    """Raised when a verdict rule input is missing, and the engine does not guess.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing input, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEVerdictRestoreFailed(SEVerdictError):
    """Raised when the test environment cannot be restored.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed restore, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEVerdictToolMissing(SEVerdictError):
    """Raised when no adapter was given and ``harness.yaml`` lists no AI tool.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing AI tool, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEVerdictTriageInvalid(SEVerdictError):
    """Raised when the triage agent gave no valid answer.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid triage answer, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEVerdictUnwritable(SEVerdictError):
    """Raised when ``verdicts.json`` cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable verdicts file, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
