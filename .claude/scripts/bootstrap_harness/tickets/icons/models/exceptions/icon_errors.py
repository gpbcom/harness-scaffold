from __future__ import annotations


class SEIconError(Exception):
    """Base class for every error raised while the icons of a document are read or checked."""


class SEIconListUnknownEntry(SEIconError):
    """Raised when a name is no entry of the list of icons."""


class SEIconListUnreadable(SEIconError):
    """Raised when ``app.yaml`` or ``document-icons.json`` is missing or unreadable, or the section is missing."""


class SEIconPageKindUnknown(SEIconError):
    """Raised when a page kind is neither ``spec`` nor ``ticket``."""
