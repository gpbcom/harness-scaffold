from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSkeletonFileException(SEInvalidModelException):
    """Exception raised when an invalid SkeletonFile is provided."""


class SESkeletonFileInvalidKind(SEInvalidSkeletonFileException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESkeletonFileInvalidTargetPath(SEInvalidSkeletonFileException):
    """Exception raised when an invalid ``target_path`` is provided."""


class SESkeletonFileInvalidTemplate(SEInvalidSkeletonFileException):
    """Exception raised when an invalid ``template`` is provided."""
