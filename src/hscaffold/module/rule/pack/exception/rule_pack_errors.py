from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.exception import SERuleError


class SERulePackError(SERuleError):
    """Base class for every error raised by the rule packs.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SERulePackAlreadyAddedError(SERulePackError):
    """Raised when a pack or a language of that name is already in the project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SERulePackBacklogUnreadableError(SERulePackError):
    """Raised when a backlog file cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SERulePackContentInvalidError(SERulePackError):
    """Raised when the index, a page, a rule file or an example of a pack is absent or invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SERulePackRuleAmbiguousError(SERulePackError):
    """Raised when several language packs have a rule of that name.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SERulePackRuleTakenError(SERulePackError):
    """Raised when the project already has a rule with an ID of the pack.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SERulePackRuleUnknownError(SERulePackError):
    """Raised when no pack of the project has that rule.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SERulePackUnknownError(SERulePackError):
    """Raised when no pack of that name was added.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SERulePackUnprovedError(SERulePackError):
    """Raised when a rule of the pack does not prove itself on its examples.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
