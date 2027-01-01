from __future__ import annotations

from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidExtensionCommentStyleException(SEInvalidModelException):
    """Base class of every exception raised while validating a ExtensionCommentStyle."""


class SEExtensionCommentStyleInvalidExtension(SEInvalidExtensionCommentStyleException):
    """Raised when ``extension`` is invalid."""


class SEExtensionCommentStyleInvalidStyle(SEInvalidExtensionCommentStyleException):
    """Raised when ``style`` is invalid."""
