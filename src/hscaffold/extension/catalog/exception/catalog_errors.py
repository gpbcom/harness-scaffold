from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SECatalogError(SEError):
    """Base class for every error raised while reading the model catalogue of a provider.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a catalogue failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECatalogInvalid(SECatalogError):
    """Raised when the data of a catalogue file does not validate or names another provider.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECatalogMissing(SECatalogError):
    """Raised when the catalogue file of a provider does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECatalogUnparsable(SECatalogError):
    """Raised when the text of a catalogue file is not valid YAML.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECatalogUnreadable(SECatalogError):
    """Raised when a catalogue file is a folder, cannot be read or is not UTF-8.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
