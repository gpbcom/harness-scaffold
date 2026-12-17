from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidChangePreviewException(SEInvalidModelException):
    """Exception raised when an invalid ChangePreview is provided."""


class SEChangePreviewDuplicatePath(SEInvalidChangePreviewException):
    """Exception raised when two changes of a preview share one ``path``."""


class SEChangePreviewInvalidChanges(SEInvalidChangePreviewException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEChangePreviewInvalidEngineFrom(SEInvalidChangePreviewException):
    """Exception raised when an invalid ``engine_from`` is provided."""


class SEChangePreviewInvalidEngineTo(SEInvalidChangePreviewException):
    """Exception raised when an invalid ``engine_to`` is provided."""


class SEChangePreviewInvalidManifest(SEInvalidChangePreviewException):
    """Exception raised when an invalid ``manifest`` is provided."""


class SEChangePreviewInvalidOverridesKept(SEInvalidChangePreviewException):
    """Exception raised when an invalid ``overrides_kept`` is provided."""


class SEChangePreviewInvalidScope(SEInvalidChangePreviewException):
    """Exception raised when an invalid ``scope`` is provided."""
