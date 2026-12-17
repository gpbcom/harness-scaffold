from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESetupConfigurationError(SEError):
    """Base class for every error raised while the wizard's answers become a configuration.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused configuration, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupConfigurationIncompleteError(SESetupConfigurationError):
    """Raised when the wizard's answers lack the project, git or project-management section."""
