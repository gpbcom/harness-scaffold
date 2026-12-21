from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError


class SEPersonaError(SEQaError):
    """Base class for every error raised while drawing the personas.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a persona failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonaModuleOff(SEPersonaError):
    """Raised when the qa module is not on under modules in harness.yaml.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a disabled module, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonaOutputInvalid(SEPersonaError):
    """Raised when the answer of the agent is still not valid YAML after its retry.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid agent output, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonaSpecsMissing(SEPersonaError):
    """Raised when the specifications folder is missing.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of missing specifications, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonaStoreUnreadable(SEPersonaError):
    """Raised when an existing persona record or index.yaml cannot be read, parsed or validated.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable persona store, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonaStoreUnwritable(SEPersonaError):
    """Raised when a persona record or index.yaml cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable persona store, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonaToolMissing(SEPersonaError):
    """Raised when harness.yaml lists no AI coding tool.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing AI coding tool, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
