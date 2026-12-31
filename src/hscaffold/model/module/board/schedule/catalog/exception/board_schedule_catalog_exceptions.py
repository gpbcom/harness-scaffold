from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardScheduleCatalogException(SEInvalidModelException):
    """Exception raised when an invalid BoardScheduleCatalog is provided."""


class SEBoardScheduleCatalogInvalidAlwaysAllow(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an invalid ``always_allow`` is provided."""


class SEBoardScheduleCatalogInvalidCloudReason(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an invalid ``cloud_reason`` is provided."""


class SEBoardScheduleCatalogInvalidPermissions(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an invalid ``permissions`` is provided."""


class SEBoardScheduleCatalogInvalidPrompt(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an invalid ``prompt`` is provided."""


class SEBoardScheduleCatalogInvalidSchedule(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an invalid ``schedule`` is provided."""


class SEBoardScheduleCatalogInvalidTaskName(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an invalid ``task_name`` is provided."""


class SEBoardScheduleCatalogWideAllow(SEInvalidBoardScheduleCatalogException):
    """Exception raised when an ``always_allow`` entry allows too much."""
