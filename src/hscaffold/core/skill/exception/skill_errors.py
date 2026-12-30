from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SESkillError(SEError):
    """Base class for every error raised while reading the harness commands and the skills."""


class SESkillCatalogInvalid(SESkillError):
    """Raised when the ``harness-commands`` section is missing, is not a list or holds an invalid command."""


class SESkillPackInvalid(SESkillError):
    """Raised when a skill has no valid front matter or body, or a name that is not the one of its folder."""


class SESkillPackUnreadable(SESkillError):
    """Raised when the folder of the skills, or a file in it, cannot be read."""
