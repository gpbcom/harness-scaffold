from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidImportPlanException(SEInvalidModelException):
    """Exception raised when an invalid ImportPlan is provided."""


class SEImportPlanInvalidChanges(SEInvalidImportPlanException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEImportPlanInvalidCreate(SEInvalidImportPlanException):
    """Exception raised when an invalid ``create`` is provided."""


class SEImportPlanInvalidNotImported(SEInvalidImportPlanException):
    """Exception raised when an invalid ``not-imported`` is provided."""


class SEImportPlanInvalidReplace(SEInvalidImportPlanException):
    """Exception raised when an invalid ``replace`` is provided."""


class SEImportPlanInvalidSource(SEInvalidImportPlanException):
    """Exception raised when an invalid ``source`` is provided."""


class SEImportPlanInvalidUnchanged(SEInvalidImportPlanException):
    """Exception raised when an invalid ``unchanged`` is provided."""
