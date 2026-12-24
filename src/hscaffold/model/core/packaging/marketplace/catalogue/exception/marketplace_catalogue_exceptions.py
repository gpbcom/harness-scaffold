from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidMarketplaceCatalogueException(SEInvalidModelException):
    """Base class of every exception raised while validating a marketplace catalogue."""


class SEMarketplaceCatalogueInvalidName(SEInvalidMarketplaceCatalogueException):
    """Raised when ``name`` is invalid."""


class SEMarketplaceCatalogueInvalidOwner(SEInvalidMarketplaceCatalogueException):
    """Raised when ``owner`` is invalid."""


class SEMarketplaceCatalogueInvalidPlugins(SEInvalidMarketplaceCatalogueException):
    """Raised when ``plugins`` is invalid."""
