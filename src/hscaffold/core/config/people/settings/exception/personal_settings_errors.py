from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEPersonalSettingsError(SEError):
    """Base class for every error raised while reading or writing the personal settings file."""


class SEPersonalSettingsInvalid(SEPersonalSettingsError):
    """Raised when the personal settings file holds a key or a value that is refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a usage error.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEPersonalSettingsUnreadable(SEPersonalSettingsError):
    """Raised when the personal settings file cannot be read or is no YAML."""


class SEPersonalSettingsUnwritable(SEPersonalSettingsError):
    """Raised when the personal settings file or its folder cannot be written."""
