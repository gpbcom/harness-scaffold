from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESetupReplayError(SEError):
    """Base class for every error raised while a setup is replayed from harness.yaml.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused replay, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESetupReplayClashError(SESetupReplayError):
    """Raised when two sources of the summary write the same path, which only a question could settle."""


class SESetupReplayConfigElsewhereError(SESetupReplayError):
    """Raised when ``--config`` names a file that is not the project folder's own harness.yaml."""


class SESetupReplayCredentialError(SESetupReplayError):
    """Raised when a value of harness.yaml looks like a credential."""


class SESetupReplayFileError(SESetupReplayError):
    """Raised when the file given to ``--config`` is missing, unreadable or not YAML."""


class SESetupReplayUnknownNameError(SESetupReplayError):
    """Raised when a name of harness.yaml is not installed in the registry."""
