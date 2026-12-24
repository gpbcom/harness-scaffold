from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScoopDocumentException(SEInvalidModelException):
    """Base class of every exception raised while validating a Scoop manifest."""


class SEScoopDocumentInvalidArchitecture(SEInvalidScoopDocumentException):
    """Raised when ``architecture`` is invalid."""


class SEScoopDocumentInvalidBin(SEInvalidScoopDocumentException):
    """Raised when ``bin`` is invalid."""


class SEScoopDocumentInvalidDescription(SEInvalidScoopDocumentException):
    """Raised when ``description`` is invalid."""


class SEScoopDocumentInvalidHomepage(SEInvalidScoopDocumentException):
    """Raised when ``homepage`` is invalid."""


class SEScoopDocumentInvalidLicense(SEInvalidScoopDocumentException):
    """Raised when ``license`` is invalid."""


class SEScoopDocumentInvalidVersion(SEInvalidScoopDocumentException):
    """Raised when ``version`` is invalid."""
