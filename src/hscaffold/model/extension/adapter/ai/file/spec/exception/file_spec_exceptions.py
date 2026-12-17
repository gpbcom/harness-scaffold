from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFileSpecException(SEInvalidModelException):
    """Exception raised when an invalid FileSpec is provided."""


class SEFileSpecInvalidKind(SEInvalidFileSpecException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEFileSpecInvalidPath(SEInvalidFileSpecException):
    """Exception raised when an invalid ``path`` is provided."""


class SEFileSpecInvalidRepositoryOnly(SEInvalidFileSpecException):
    """Exception raised when an invalid ``repository_only`` is provided."""


class SEFileSpecInvalidTemplate(SEInvalidFileSpecException):
    """Exception raised when an invalid ``template`` is provided."""


class SEFileSpecInvalidTemplateVersion(SEInvalidFileSpecException):
    """Exception raised when an invalid ``template_version`` is provided."""
