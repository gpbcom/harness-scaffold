from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SELanguagePackError(SEError):
    """Base class for every error raised by a language pack.

    Attributes:
        pack_id (str): The id of the pack that failed.
    """

    def __init__(self, pack_id: str, cause: str, action: str) -> None:
        """Create one language pack error from the pack's id, its cause and its action.

        Args:
            pack_id (str): The id of the pack that failed.
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        self.pack_id = pack_id.strip()
        super().__init__(cause, action)


class SELanguagePackCommandsRefusedError(SELanguagePackError):
    """Raised when the entry of a pack that takes no commands holds ``commands``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of refused commands, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SELanguagePackSettingsUnreadableError(SELanguagePackError):
    """Raised when a configuration file of the pack cannot be parsed."""


class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError):
    """Raised when a configuration file matches a name pattern of the pack and none of its readers reads it."""


class SELanguagePackTargetOutsideError(SELanguagePackError):
    """Raised when a skeleton target is outside the folders of the pack."""


class SELanguagePackToolchainUnknownError(SELanguagePackError):
    """Raised when a toolchain is not declared by the pack.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown toolchain, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
