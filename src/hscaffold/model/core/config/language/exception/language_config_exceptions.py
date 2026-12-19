from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating an entry of ``languages``."""


class SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException):
    """Raised when ``languages.commands`` is invalid."""


class SELanguageConfigInvalidId(SEInvalidLanguageConfigException):
    """Raised when ``languages.id`` is invalid."""


class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException):
    """Raised when ``languages.toolchain`` is invalid."""


class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException):
    """Raised when ``languages.toolchain`` is not one of the toolchains its pack declares."""
