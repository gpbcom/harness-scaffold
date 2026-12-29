from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScratchAreaException(SEInvalidModelException):
    """Exception raised when an invalid ScratchArea is provided."""


class SEScratchAreaBaseTreeMismatch(SEInvalidScratchAreaException):
    """Exception raised when ``base_tree`` does not match the kind of the area."""


class SEScratchAreaInvalidBaseTree(SEInvalidScratchAreaException):
    """Exception raised when an invalid ``base_tree`` is provided."""


class SEScratchAreaInvalidKind(SEInvalidScratchAreaException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEScratchAreaInvalidRoot(SEInvalidScratchAreaException):
    """Exception raised when an invalid ``root`` is provided."""


class SEScratchAreaInvalidWorkdir(SEInvalidScratchAreaException):
    """Exception raised when an invalid ``workdir`` is provided."""


class SEScratchAreaWorkdirOutsideRoot(SEInvalidScratchAreaException):
    """Exception raised when ``workdir`` is neither ``root`` nor below it."""
