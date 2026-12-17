from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SERegistryError(SEError):
    """Base class for every error raised while finding or loading a pack or an adapter."""


class SERegistryContractError(SERegistryError):
    """Raised when a pack or an adapter fails the interface check of its kind."""


class SERegistryDuplicateNameError(SERegistryError):
    """Raised when two packages register the same name for one kind."""


class SERegistryImportError(SERegistryError):
    """Raised when a pack or an adapter fails to import."""


class SERegistryUnknownNameError(SERegistryError):
    """Raised when a name is asked for and is not installed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown name, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
