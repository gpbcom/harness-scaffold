from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLanguageFindingException(SEInvalidModelException):
    """Exception raised when an invalid LanguageFinding is provided."""


class SELanguageFindingInvalidConfigFiles(SEInvalidLanguageFindingException):
    """Exception raised when an invalid ``config_files`` is provided."""


class SELanguageFindingInvalidFolders(SEInvalidLanguageFindingException):
    """Exception raised when an invalid ``folders`` is provided."""


class SELanguageFindingInvalidId(SEInvalidLanguageFindingException):
    """Exception raised when an invalid ``id`` is provided."""


class SELanguageFindingInvalidName(SEInvalidLanguageFindingException):
    """Exception raised when an invalid ``name`` is provided."""


class SELanguageFindingInvalidPackageManager(SEInvalidLanguageFindingException):
    """Exception raised when an invalid ``package_manager`` is provided."""
