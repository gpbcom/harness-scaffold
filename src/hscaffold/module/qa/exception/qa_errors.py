from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEQaError(SEError):
    """Base class for every error raised while reading the contracts of the QA fleet.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a QA failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaContractInvalid(SEQaError):
    """Raised when the data of a contract is refused by the model of that contract.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid contract, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaContractUnreadable(SEQaError):
    """Raised when a contract file is missing, cannot be read or parsed, or a schema or example is no object.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable contract, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
