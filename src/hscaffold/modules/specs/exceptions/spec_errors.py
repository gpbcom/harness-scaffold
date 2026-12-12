from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.exceptions import SEError
from hscaffold.exceptions.enums import ExitCode


class SESpecError(SEError):
    """Base class for every error raised while creating the specifications folder.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a specifications failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecFolderForeignFile(SESpecError):
    """Raised when a file that is not a specification is in the specifications folder.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a foreign file, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecFolderInvalid(SESpecError):
    """Raised when the folder given is empty, absolute or has a ``.`` or ``..`` segment.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid folder, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecModuleOff(SESpecError):
    """Raised when ``modules.specs`` is false.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a disabled module, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecTemplateNoSection(SESpecError):
    """Raised when an overriding page template has no ``## `` section.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a template without a section, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecTemplateSectionRemoved(SESpecError):
    """Raised when an overriding page template lacks a required section.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a removed section, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecTemplateSetUnreadable(SESpecError):
    """Raised when the ``templates.yaml`` of a template set is missing, unreadable, not YAML or invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable template set, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
