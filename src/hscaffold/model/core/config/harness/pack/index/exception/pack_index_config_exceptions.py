from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidPackIndexConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating an entry of ``packs.index``."""


class SEPackIndexConfigInvalidTag(SEInvalidPackIndexConfigException):
    """Raised when ``packs.index.tag`` is invalid."""


class SEPackIndexConfigInvalidUrl(SEInvalidPackIndexConfigException):
    """Raised when ``packs.index.url`` is invalid."""
