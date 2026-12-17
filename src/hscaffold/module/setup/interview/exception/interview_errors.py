from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEInterviewError(SEError):
    """Base class for every error raised while running the requirements interview.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an interview failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewConfirmerMissing(SEInterviewError):
    """Raised when a confirmation of the record names nobody.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a confirmation with no name, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEInterviewMarkersUnreadable(SEInterviewError):
    """Raised when the markers catalogue of the scan cannot be read or is invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable markers catalogue, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewOptionUnknown(SEInterviewError):
    """Raised when an answer names an option the question does not offer.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown option, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEInterviewOptionsConflict(SEInterviewError):
    """Raised when more than one of ``--report``, ``--resume``, ``--review`` and ``--topic`` is given.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of conflicting options, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEInterviewReasonMissing(SEInterviewError):
    """Raised when a topic is left open or not applicable with no reason.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an missing reason, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEInterviewRecordConflicted(SEInterviewError):
    """Raised when the interview record holds Git conflict markers.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a conflicted record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewRecordMissing(SEInterviewError):
    """Raised when there is no interview record to read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewRecordUnparsable(SEInterviewError):
    """Raised when the interview record cannot be read or parsed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unparsable record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewRecordUnsettled(SEInterviewError):
    """Raised when a record that still has unsettled topics or proposals is confirmed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unsettled record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewRecordUnwritable(SEInterviewError):
    """Raised when the interview record cannot be created or written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewToolMissing(SEInterviewError):
    """Raised when there is no AI coding tool to interview with.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an missing AI tool, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEInterviewTopicUnknown(SEInterviewError):
    """Raised when a question names a topic the record lacks.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown topic, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
