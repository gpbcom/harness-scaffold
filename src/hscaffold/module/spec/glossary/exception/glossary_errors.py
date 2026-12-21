from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEGlossaryError(SEError):
    """Base class for every error raised while reading the glossary page.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a glossary failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEGlossaryUnreadable(SEGlossaryError):
    """Raised when the glossary page is missing, is not UTF-8 text, has no term table or holds an invalid row.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable glossary, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
