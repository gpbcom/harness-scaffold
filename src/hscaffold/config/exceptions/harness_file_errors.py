from __future__ import annotations

from hscaffold.exceptions import SEError


class SEHarnessFileError(SEError):
    """Base class for every error raised while reading or writing harness.yaml."""


class SEHarnessFileMissing(SEHarnessFileError):
    """Raised when harness.yaml does not exist at the path given."""


class SEHarnessFileUnparsable(SEHarnessFileError):
    """Raised when harness.yaml is not valid YAML."""


class SEHarnessFileUnreadable(SEHarnessFileError):
    """Raised when harness.yaml exists but cannot be read."""


class SEHarnessFileUnwritable(SEHarnessFileError):
    """Raised when harness.yaml cannot be written."""
