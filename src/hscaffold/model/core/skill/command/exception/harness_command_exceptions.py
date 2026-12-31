from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHarnessCommandException(SEInvalidModelException):
    """Base class of every exception raised while validating a command of the harness."""


class SEHarnessCommandInvalidArguments(SEInvalidHarnessCommandException):
    """Raised when a command's ``arguments`` is invalid."""


class SEHarnessCommandInvalidConfirms(SEInvalidHarnessCommandException):
    """Raised when a command's ``confirms`` is invalid."""


class SEHarnessCommandInvalidKind(SEInvalidHarnessCommandException):
    """Raised when a command's ``kind`` is invalid."""


class SEHarnessCommandInvalidName(SEInvalidHarnessCommandException):
    """Raised when a command's ``name`` is invalid."""


class SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException):
    """Raised when a command's ``needs-scheduler`` is invalid."""


class SEHarnessCommandInvalidSideEffects(SEInvalidHarnessCommandException):
    """Raised when a command's ``side-effects`` is invalid."""


class SEHarnessCommandInvalidSummary(SEInvalidHarnessCommandException):
    """Raised when a command's ``summary`` is invalid."""


class SEHarnessCommandInvalidWords(SEInvalidHarnessCommandException):
    """Raised when a command's ``words`` is invalid."""


class SEHarnessCommandNoWords(SEInvalidHarnessCommandException):
    """Raised when a command a person runs has no words."""
