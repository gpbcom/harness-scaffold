from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSkillDefinitionException(SEInvalidModelException):
    """Base class of every exception raised while validating a skill definition."""


class SESkillDefinitionInvalidBody(SEInvalidSkillDefinitionException):
    """Raised when a skill definition's ``body`` is invalid."""


class SESkillDefinitionInvalidDescription(SEInvalidSkillDefinitionException):
    """Raised when a skill definition's ``description`` is invalid."""


class SESkillDefinitionInvalidName(SEInvalidSkillDefinitionException):
    """Raised when a skill definition's ``name`` is invalid."""


class SESkillDefinitionInvalidSideEffects(SEInvalidSkillDefinitionException):
    """Raised when a skill definition's ``side-effects`` is invalid."""
