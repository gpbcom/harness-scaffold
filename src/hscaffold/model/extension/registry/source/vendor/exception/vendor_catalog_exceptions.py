from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVendorCatalogException(SEInvalidModelException):
    """Exception raised when an invalid VendorCatalog is provided."""


class SEVendorCatalogInvalidModels(SEInvalidVendorCatalogException):
    """Exception raised when an invalid ``models`` is provided."""


class SEVendorCatalogInvalidProviders(SEInvalidVendorCatalogException):
    """Exception raised when an invalid ``providers`` is provided."""


class SEVendorCatalogInvalidTools(SEInvalidVendorCatalogException):
    """Exception raised when an invalid ``tools`` is provided."""
