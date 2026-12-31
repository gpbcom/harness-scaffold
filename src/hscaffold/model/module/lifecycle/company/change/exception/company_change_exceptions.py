from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCompanyChangeException(SEInvalidModelException):
    """Exception raised when an invalid CompanyChange is provided."""


class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException):
    """Exception raised when an invalid ``current`` is provided."""


class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException):
    """Exception raised when an invalid ``files`` is provided."""


class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException):
    """Exception raised when an invalid ``keys`` is provided."""


class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException):
    """Exception raised when an invalid ``offered`` is provided."""


class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException):
    """Exception raised when an invalid ``source`` is provided."""
