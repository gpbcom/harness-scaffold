from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRenderedFileException(SEInvalidModelException):
    """Exception raised when an invalid RenderedFile is provided."""


class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException):
    """Exception raised when an invalid ``template_id`` is provided."""


class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException):
    """Exception raised when an invalid ``template_version`` is provided."""


class SERenderedFileInvalidText(SEInvalidRenderedFileException):
    """Exception raised when an invalid ``text`` is provided."""
