from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidApiDocumentException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating an API document of ``git.pipeline`` in harness.yaml."""


class SEApiDocumentInvalidExportCommand(SEInvalidApiDocumentException):
    """Raised when the ``export-command`` of an API document is invalid."""


class SEApiDocumentInvalidPath(SEInvalidApiDocumentException):
    """Raised when the ``path`` of an API document is invalid."""


class SEApiDocumentInvalidSeedVariable(SEInvalidApiDocumentException):
    """Raised when the ``seed-variable`` of an API document is invalid."""
