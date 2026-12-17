from __future__ import annotations

from hscaffold.core.exception import SEError


class SEGitError(SEError):
    """Raised when Git is missing, cannot start, times out or exits with an error."""
