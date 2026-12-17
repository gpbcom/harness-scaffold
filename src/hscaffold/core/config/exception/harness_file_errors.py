from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEHarnessFileError(SEError):
    """Base class for every error raised while reading or writing harness.yaml."""


class SEHarnessFileKeyInvalid(SEHarnessFileError):
    """Raised when a key or a value written to harness.yaml is refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a usage error.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEHarnessFileMissing(SEHarnessFileError):
    """Raised when harness.yaml does not exist at the path given."""


class SEHarnessFileUnparsable(SEHarnessFileError):
    """Raised when harness.yaml is not valid YAML."""


class SEHarnessFileUnreadable(SEHarnessFileError):
    """Raised when harness.yaml exists but cannot be read."""


class SEHarnessFileUnwritable(SEHarnessFileError):
    """Raised when harness.yaml cannot be written."""
