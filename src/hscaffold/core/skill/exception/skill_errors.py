from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SESkillError(SEError):
    """Base class for every error raised while reading the harness commands."""


class SESkillCatalogInvalid(SESkillError):
    """Raised when the ``harness-commands`` section is missing, is not a list or holds an invalid command."""
