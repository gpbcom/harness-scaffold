from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidArtefactFileException(SEInvalidModelException):
    """Exception raised when an invalid ArtefactFile is provided."""


class SEArtefactFileInvalidArtefact(SEInvalidArtefactFileException):
    """Exception raised when an invalid ``artefact`` is provided."""


class SEArtefactFileInvalidPath(SEInvalidArtefactFileException):
    """Exception raised when an invalid ``path`` is provided."""


class SEArtefactFileInvalidSha256(SEInvalidArtefactFileException):
    """Exception raised when an invalid ``sha256`` is provided."""
