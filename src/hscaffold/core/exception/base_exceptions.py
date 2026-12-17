from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode


class SEException(Exception):
    """Root of every exception of the engine.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a command that ends on this exception.
        cause (str): One sentence that names the file, key, tool or value involved.
        action (str): One sentence that says what to do next.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

    def __init__(self, cause: str, action: str) -> None:
        """Create one exception from its cause and its action.

        Args:
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        self.cause = cause.strip()
        self.action = action.strip()
        super().__init__(self.message)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def exit_code(self) -> ExitCode:
        """Return the exit code of this exception.

        Returns:
            ExitCode: The ``EXIT_CODE`` of its class.
        """
        return type(self).EXIT_CODE

    @property
    def message(self) -> str:
        """Return the cause and the action, one sentence per line.

        Returns:
            str: The cause, a line break and the action.
        """
        return f"{self.cause}\n{self.action}"


class SEError(SEException):
    """Base of every error family ``SE<Domain>Error``, a failed run or check.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failure.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInvalidModelException(SEException):
    """Base of every ``SEInvalid<Model>Exception``, an invalid configuration or input.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid input.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
