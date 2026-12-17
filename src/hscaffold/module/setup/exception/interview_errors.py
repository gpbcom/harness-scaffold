from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEInterviewError(SEError):
    """Base class for every error raised while reading the data of the requirements interview.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an interview failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewFileInvalid(SEInterviewError):
    """Raised when the data of an interview file does not validate against its model.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewFileMissing(SEInterviewError):
    """Raised when an interview file does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewFileUnparsable(SEInterviewError):
    """Raised when the text of an interview file is not valid YAML.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewFileUnreadable(SEInterviewError):
    """Raised when an interview file is a folder, cannot be read or is not UTF-8.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewFragmentRefused(SEInterviewError):
    """Raised when a pack fragment names an unknown topic or question, or adds a question id the topic holds.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInterviewVersionMismatch(SEInterviewError):
    """Raised when the two parts of the catalogue carry different versions.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
