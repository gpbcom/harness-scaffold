from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRetroNoteException(SEInvalidModelException):
    """Exception raised when an invalid RetroNote is provided."""


class SERetroNoteInvalidSource(SEInvalidRetroNoteException):
    """Exception raised when an invalid ``source`` is provided."""


class SERetroNoteInvalidText(SEInvalidRetroNoteException):
    """Exception raised when an invalid ``text`` is provided."""
