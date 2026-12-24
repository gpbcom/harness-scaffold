from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScoopInstallerException(SEInvalidModelException):
    """Base class of every exception raised while validating a Scoop installer."""


class SEScoopInstallerInvalidExtractDir(SEInvalidScoopInstallerException):
    """Raised when ``extract_dir`` is invalid."""


class SEScoopInstallerInvalidHash(SEInvalidScoopInstallerException):
    """Raised when ``hash`` is invalid."""


class SEScoopInstallerInvalidUrl(SEInvalidScoopInstallerException):
    """Raised when ``url`` is invalid."""
