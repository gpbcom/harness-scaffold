from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidPacksConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``packs``."""


class SEPacksConfigInvalidIndex(SEInvalidPacksConfigException):
    """Raised when ``packs.index`` is invalid."""
