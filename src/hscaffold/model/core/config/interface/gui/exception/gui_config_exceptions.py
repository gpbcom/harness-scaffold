from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidGuiConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``gui``."""


class SEGuiConfigInvalidDefaultLanguage(SEInvalidGuiConfigException):
    """Raised when ``gui.default-language`` is not a language code."""


class SEGuiConfigInvalidInterfaces(SEInvalidGuiConfigException):
    """Raised when ``gui.interfaces`` is not a list of interfaces with distinct names."""


class SEGuiConfigInvalidStates(SEInvalidGuiConfigException):
    """Raised when ``gui.states`` is not a non-empty list of distinct state names."""
