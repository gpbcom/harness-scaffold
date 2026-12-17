from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEGenerationError(SEError):
    """Base class for every error raised while generating files."""


class SEGenerationFileUnwritable(SEGenerationError):
    """Raised when a generated file or its folder cannot be written."""


class SEGenerationPackClash(SEGenerationError):
    """Raised when two packs or tools claim one file, or two paths that differ only by case.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a clash, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEGenerationPackFolderClash(SEGenerationError):
    """Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a clash, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEGenerationPackOutsideFolders(SEGenerationError):
    """Raised when a pack's file lies outside the folders it owns."""
