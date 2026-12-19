from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookAnswerException(SEInvalidModelException):
    """Exception raised when an invalid HookAnswer is provided."""


class SEHookAnswerInvalidExitCode(SEInvalidHookAnswerException):
    """Exception raised when an invalid ``exit_code`` is provided."""


class SEHookAnswerInvalidStderr(SEInvalidHookAnswerException):
    """Exception raised when an invalid ``stderr`` is provided."""


class SEHookAnswerInvalidStdout(SEInvalidHookAnswerException):
    """Exception raised when an invalid ``stdout`` is provided."""
