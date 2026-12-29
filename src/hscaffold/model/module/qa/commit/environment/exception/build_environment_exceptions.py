from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBuildEnvironmentException(SEInvalidModelException):
    """Exception raised when an invalid BuildEnvironment is provided."""


class SEBuildEnvironmentInvalidAddress(SEInvalidBuildEnvironmentException):
    """Exception raised when an invalid ``address`` is provided."""


class SEBuildEnvironmentInvalidBuild(SEInvalidBuildEnvironmentException):
    """Exception raised when an invalid ``build`` is provided."""


class SEBuildEnvironmentInvalidContract(SEInvalidBuildEnvironmentException):
    """Exception raised when an invalid ``contract`` is provided."""
