from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidConsoleScriptException(SEInvalidModelException):
    """Base class of every exception raised while validating a console script."""


class SEConsoleScriptInvalidName(SEInvalidConsoleScriptException):
    """Raised when ``name`` is invalid."""


class SEConsoleScriptInvalidTarget(SEInvalidConsoleScriptException):
    """Raised when ``target`` is invalid."""
