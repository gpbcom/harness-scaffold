from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTreeLanguageException(SEInvalidModelException):
    """Exception raised when an invalid TreeLanguage is provided."""


class SETreeLanguageInvalidFunction(SEInvalidTreeLanguageException):
    """Exception raised when an invalid ``function`` is provided."""


class SETreeLanguageInvalidId(SEInvalidTreeLanguageException):
    """Exception raised when an invalid ``id`` is provided."""


class SETreeLanguageInvalidModule(SEInvalidTreeLanguageException):
    """Exception raised when an invalid ``module`` is provided."""


class SETreeLanguageInvalidSuffixes(SEInvalidTreeLanguageException):
    """Exception raised when an invalid ``suffixes`` is provided."""
