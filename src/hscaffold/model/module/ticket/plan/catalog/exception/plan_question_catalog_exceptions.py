from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPlanQuestionCatalogException(SEInvalidModelException):
    """Exception raised when an invalid PlanQuestionCatalog is provided."""


class SEPlanQuestionCatalogInvalidPatterns(SEInvalidPlanQuestionCatalogException):
    """Exception raised when invalid ``compose``, ``data_model``, ``image`` or ``storage`` patterns are provided."""


class SEPlanQuestionCatalogInvalidRequirements(SEInvalidPlanQuestionCatalogException):
    """Exception raised when invalid ``requirements`` are provided."""
