from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidToolLayoutException(SEInvalidModelException):
    """Base class of every exception raised while validating a tool layout."""


class SEToolLayoutInvalidCatalogue(SEInvalidToolLayoutException):
    """Raised when ``catalogue`` is invalid."""


class SEToolLayoutInvalidManifest(SEInvalidToolLayoutException):
    """Raised when ``manifest`` is invalid."""


class SEToolLayoutInvalidMcp(SEInvalidToolLayoutException):
    """Raised when ``mcp`` is invalid."""


class SEToolLayoutInvalidOnboarding(SEInvalidToolLayoutException):
    """Raised when ``onboarding`` is invalid."""


class SEToolLayoutInvalidSkills(SEInvalidToolLayoutException):
    """Raised when ``skills`` is invalid."""


class SEToolLayoutInvalidValidator(SEInvalidToolLayoutException):
    """Raised when ``validator`` is invalid."""
