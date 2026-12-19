from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating a command of a ``languages`` entry."""


class SELanguageCommandConfigInvalidCommand(SEInvalidLanguageCommandConfigException):
    """Raised when ``languages.commands.command`` is invalid."""


class SELanguageCommandConfigInvalidWorkingFolder(SEInvalidLanguageCommandConfigException):
    """Raised when ``languages.commands.working-folder`` is invalid."""
