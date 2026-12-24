from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHarnessCommandCatalogException(SEInvalidModelException):
    """Base class of every exception raised while validating the catalogue of harness commands."""


class SEHarnessCommandCatalogDuplicateName(SEInvalidHarnessCommandCatalogException):
    """Raised when two commands of the catalogue have the same name."""


class SEHarnessCommandCatalogInvalidCommands(SEInvalidHarnessCommandCatalogException):
    """Raised when the catalogue's ``commands`` is not a list."""
