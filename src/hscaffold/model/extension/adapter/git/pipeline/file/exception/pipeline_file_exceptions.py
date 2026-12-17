from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPipelineFileException(SEInvalidModelException):
    """Exception raised when an invalid PipelineFile is provided."""


class SEPipelineFileInvalidKind(SEInvalidPipelineFileException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPipelineFileInvalidPath(SEInvalidPipelineFileException):
    """Exception raised when an invalid ``path`` is provided."""


class SEPipelineFileInvalidTemplate(SEInvalidPipelineFileException):
    """Exception raised when an invalid ``template`` is provided."""
