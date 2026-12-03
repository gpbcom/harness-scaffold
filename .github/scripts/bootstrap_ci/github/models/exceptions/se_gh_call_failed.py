from __future__ import annotations

from bootstrap_ci.commands.models.exceptions import SECiError


class SEGhCallFailed(SECiError):
    """Raised when a call of ``gh`` exits with an error."""
