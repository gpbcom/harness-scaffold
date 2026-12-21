from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWordingCatalogException(SEInvalidModelException):
    """Exception raised when an invalid WordingCatalog is provided."""


class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException):
    """Exception raised when invalid ``empty_bodies`` are provided."""


class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException):
    """Exception raised when invalid ``requirement_kinds`` are provided."""


class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException):
    """Exception raised when an invalid ``statement_length_words`` is provided."""


class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException):
    """Exception raised when invalid ``scenario_headings`` are provided."""


class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException):
    """Exception raised when an invalid ``statement_heading`` is provided."""


class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException):
    """Exception raised when invalid word lists are provided."""
