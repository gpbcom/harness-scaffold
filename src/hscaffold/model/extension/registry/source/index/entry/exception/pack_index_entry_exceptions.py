from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackIndexEntryException(SEInvalidModelException):
    """Exception raised when an invalid PackIndexEntry is provided."""


class SEPackIndexEntryInvalidHomepage(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``homepage`` is provided."""


class SEPackIndexEntryInvalidKind(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPackIndexEntryInvalidLicence(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``licence`` is provided."""


class SEPackIndexEntryInvalidName(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackIndexEntryInvalidOwner(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEPackIndexEntryInvalidSource(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``source`` is provided."""


class SEPackIndexEntryInvalidWithdrawn(SEInvalidPackIndexEntryException):
    """Exception raised when an invalid ``withdrawn`` is provided."""
