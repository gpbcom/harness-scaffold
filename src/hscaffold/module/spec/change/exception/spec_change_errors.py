from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError


class SESpecChangeError(SESpecError):
    """Base class for every error raised while proposing, checking, merging and archiving a change.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a change failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecChangeFormatOff(SESpecChangeError):
    """Raised when the specifications are not set to the delta change format.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an off change format, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecChangeNotMerged(SESpecChangeError):
    """Raised when a proposal is archived before it is merged.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a proposal not merged, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecChangeNotOpen(SESpecChangeError):
    """Raised when a proposal that is not open is checked or merged.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a proposal not open, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecChangeProposalExists(SESpecChangeError):
    """Raised when a proposal or its archive exists already.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an existing proposal, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecChangeProposalInvalid(SESpecChangeError):
    """Raised when a proposal file cannot be read or is refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid proposal, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecChangeProposalMissing(SESpecChangeError):
    """Raised when the proposal of a ticket does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing proposal, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecChangeTicketInvalid(SESpecChangeError):
    """Raised when a ticket is not of the form ``T<phase>.<nn>``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid ticket, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
