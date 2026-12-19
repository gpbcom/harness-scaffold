from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidPictureConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the picture folders of ``gui``."""


class SEPictureConfigInvalidFolder(SEInvalidPictureConfigException):
    """Raised when the ``folder`` of ``gui.mockups`` or ``gui.screenshots`` is not a relative path."""
