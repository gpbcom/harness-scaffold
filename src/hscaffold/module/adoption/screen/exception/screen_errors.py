from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEScreenError(SEAdoptionError):
    """Base class for every error raised while finding the screens of an application.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a screen failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScreenAccountRefusedError(SEScreenError):
    """Raised when an account is not marked ``kind: test``, or is marked real.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused account, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEScreenConfigMissingError(SEScreenError):
    """Raised when ``gui.adopt``, its ``start-command`` or its ``base-url`` is not given.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing configuration, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEScreenInventoryUnwritableError(SEScreenError):
    """Raised when the inventory file cannot be read or written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable inventory, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScreenStartError(SEScreenError):
    """Raised when the start command ended before the address answered.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed start, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEScreenStartTimeoutError(SEScreenError):
    """Raised when the address did not answer within ``gui.adopt.start-timeout-s``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a start timeout, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
