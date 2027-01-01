from __future__ import annotations

from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidMarketplaceOwnerException(SEInvalidModelException):
    """Base class of every exception raised while validating a MarketplaceOwner."""


class SEMarketplaceOwnerInvalidName(SEInvalidMarketplaceOwnerException):
    """Raised when ``name`` is invalid."""
