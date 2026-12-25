from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidPluginSkillException(SEInvalidModelException):
    """Base class of every exception raised while validating a plugin skill."""


class SEPluginSkillInvalidName(SEInvalidPluginSkillException):
    """Raised when ``name`` is invalid."""


class SEPluginSkillInvalidText(SEInvalidPluginSkillException):
    """Raised when ``text`` is invalid."""
