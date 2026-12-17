from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProviderCatalogException(SEInvalidModelException):
    """Exception raised when an invalid ProviderCatalog is provided."""


class SEProviderCatalogInvalidModels(SEInvalidProviderCatalogException):
    """Exception raised when an invalid ``models`` is provided."""


class SEProviderCatalogInvalidProvider(SEInvalidProviderCatalogException):
    """Exception raised when an invalid ``provider`` is provided."""


class SEProviderCatalogInvalidReasoning(SEInvalidProviderCatalogException):
    """Exception raised when an invalid ``reasoning`` is provided."""


class SEProviderCatalogInvalidReasoningKind(SEInvalidProviderCatalogException):
    """Exception raised when an invalid ``reasoning_kind`` is provided."""


class SEProviderCatalogInvalidTiers(SEInvalidProviderCatalogException):
    """Exception raised when an invalid ``tiers`` is provided."""


class SEProviderCatalogInvalidVersion(SEInvalidProviderCatalogException):
    """Exception raised when an invalid ``version`` is provided."""


class SEProviderCatalogReasoningMismatch(SEInvalidProviderCatalogException):
    """Exception raised when the reasoning levels do not match the reasoning kind."""


class SEProviderCatalogTierWithoutModel(SEInvalidProviderCatalogException):
    """Exception raised when a tier names a model that has no entry."""
