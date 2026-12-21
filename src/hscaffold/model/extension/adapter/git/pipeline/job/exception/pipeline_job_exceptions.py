from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPipelineJobException(SEInvalidModelException):
    """Exception raised when an invalid PipelineJob is provided."""


class SEPipelineJobInvalidCalls(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``calls`` is provided."""


class SEPipelineJobInvalidCommand(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``command`` is provided."""


class SEPipelineJobInvalidJob(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``job`` is provided."""


class SEPipelineJobInvalidLineEnd(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``line-end`` is provided."""


class SEPipelineJobInvalidLineStart(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``line-start`` is provided."""


class SEPipelineJobInvalidPath(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``path`` is provided."""


class SEPipelineJobInvalidStep(SEInvalidPipelineJobException):
    """Exception raised when an invalid ``step`` is provided."""
