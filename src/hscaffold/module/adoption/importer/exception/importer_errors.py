from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEImporterError(SEAdoptionError):
    """Base class for every error raised while importing a BMAD or OpenSpec project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an importer failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEImporterLayoutUnknown(SEImporterError):
    """Raised when the source folder is missing or its layout is unknown.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown layout, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEImporterMapUnreadable(SEImporterError):
    """Raised when the import map cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable map, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEImporterPageUnwritable(SEImporterError):
    """Raised when a page of the specifications cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable page, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEImporterSourceUnreadable(SEImporterError):
    """Raised when a source file cannot be read as UTF-8.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable source, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEImporterSpecsMissing(SEImporterError):
    """Raised when harness.yaml or the specifications folder is missing.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of missing specifications, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
