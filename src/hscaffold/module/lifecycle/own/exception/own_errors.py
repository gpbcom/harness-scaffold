from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.exception import SELifecycleError


class SEOwnError(SELifecycleError):
    """Base class for every error raised while marking or unmarking a team-owned file.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused request, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEOwnClashUnmovable(SEOwnError):
    """Raised when a clashing file cannot be renamed or copied.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed move, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEOwnNotInstalled(SEOwnError):
    """Raised when the scope has no manifest.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a scope with no harness, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEOwnPathGenerated(SEOwnError):
    """Raised when a path is a managed file, an exception or a personal settings file.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a generated path, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEOwnPathInvalid(SEOwnError):
    """Raised when a path is absolute, has a drive, or an empty, ``.`` or ``..`` segment.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid path, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEOwnPathMissing(SEOwnError):
    """Raised when there is no file at a path.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing file, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEOwnPathNotInToolFolder(SEOwnError):
    """Raised when a path is in no folder of a chosen tool.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a path outside the tools, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEOwnPathNotOwned(SEOwnError):
    """Raised when a path is not a team-owned entry.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a path the team does not own, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
