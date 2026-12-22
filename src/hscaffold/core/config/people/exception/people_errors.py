from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEPeopleError(SEError):
    """Base class for every error raised while checking the people of the team."""


class SEPeopleAccountAutomation(SEPeopleError):
    """Raised when the git account of a person is an automation, not a person.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a usage error.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEPeopleAccountUnknown(SEPeopleError):
    """Raised when the git host does not know the git account of a person.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a usage error.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
