from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError


class SEDataModelError(SESpecError):
    """Base class for every error raised while the data model is drafted from the personas and the entities.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a data model failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDataModelAgentFailed(SEDataModelError):
    """Raised when the agent that drafts the data model fails.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed agent, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDataModelNotConfirmed(SEDataModelError):
    """Raised when the personas and the entities are not confirmed complete.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing confirmation, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDataModelPageRefused(SEDataModelError):
    """Raised when a page of the data model is refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused page, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
