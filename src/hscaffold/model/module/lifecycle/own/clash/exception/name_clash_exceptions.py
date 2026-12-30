from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNameClashException(SEInvalidModelException):
    """Exception raised when an invalid NameClash is provided."""


class SENameClashInvalidChoice(SEInvalidNameClashException):
    """Exception raised when an invalid ``choice`` is provided."""


class SENameClashInvalidHiddenCommand(SEInvalidNameClashException):
    """Exception raised when an invalid ``hidden_command`` is provided."""


class SENameClashInvalidPath(SEInvalidNameClashException):
    """Exception raised when an invalid ``path`` is provided."""


class SENameClashInvalidRenamedTo(SEInvalidNameClashException):
    """Exception raised when an invalid ``renamed_to`` is provided."""


class SENameClashSamePath(SEInvalidNameClashException):
    """Exception raised when ``renamed_to`` is the same as ``path``."""
