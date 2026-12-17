from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCiStepException(SEInvalidModelException):
    """Exception raised when an invalid CiStep is provided."""


class SECiStepInvalidArguments(SEInvalidCiStepException):
    """Exception raised when invalid ``arguments`` are provided."""


class SECiStepInvalidName(SEInvalidCiStepException):
    """Exception raised when an invalid ``name`` is provided."""


class SECiStepInvalidToolVersions(SEInvalidCiStepException):
    """Exception raised when invalid ``tool_versions`` are provided."""


class SECiStepInvalidWorkingFolder(SEInvalidCiStepException):
    """Exception raised when an invalid ``working_folder`` is provided."""
