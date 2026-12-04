from __future__ import annotations

from hscaffold.exceptions import SEError


class SEGenerationError(SEError):
    """Base class for every error raised while generating files."""


class SEGenerationFileUnwritable(SEGenerationError):
    """Raised when a generated file or its folder cannot be written."""
