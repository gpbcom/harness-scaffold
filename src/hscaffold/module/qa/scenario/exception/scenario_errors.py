from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError


class SEScenarioError(SEQaError):
    """Base class for every error raised while compiling the scenarios of a release.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a scenario failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioAnswerInvalid(SEScenarioError):
    """Raised when the compiler agent gave no usable answer.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid answer, ``ExitCode.FAILURE``.

    Notes:
        - The run is not done, it has no structured result, or ``ScenarioAnswer`` refuses it.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioCompileFailed(SEScenarioError):
    """Raised when the compile-failed share of the delta passed the limit.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a compile failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioPersonaMissing(SEScenarioError):
    """Raised when the personas folder is missing or holds no persona file.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing persona, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioRefused(SEScenarioError):
    """Raised when a scenario is refused by the engine's own checks.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused scenario, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioSpecUnreadable(SEScenarioError):
    """Raised when the specifications folder is missing, is no folder, or a page cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable specification, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioTicketUnreadable(SEScenarioError):
    """Raised when the ticket's ``TICKET.md`` is missing or cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable ticket, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioToolMissing(SEScenarioError):
    """Raised when no adapter was given and ``harness.yaml`` lists no AI tool.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing AI tool, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScenarioUnwritable(SEScenarioError):
    """Raised when a scenario file cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable scenario, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
