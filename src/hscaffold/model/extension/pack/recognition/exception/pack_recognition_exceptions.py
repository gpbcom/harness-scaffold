from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackRecognitionException(SEInvalidModelException):
    """Exception raised when an invalid PackRecognition is provided."""


class SEPackRecognitionInvalidFolders(SEInvalidPackRecognitionException):
    """Exception raised when invalid ``folders`` are provided."""


class SEPackRecognitionInvalidPackageManager(SEInvalidPackRecognitionException):
    """Exception raised when an invalid ``package_manager`` is provided."""
