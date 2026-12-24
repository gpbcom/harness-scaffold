from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInferenceConfigException(SEInvalidModelException):
    """Exception raised when an invalid InferenceConfig is provided."""


class SEInferenceConfigInvalidAiTool(SEInvalidInferenceConfigException):
    """Exception raised when an invalid ``ai-tool`` is provided."""


class SEInferenceConfigInvalidEnabled(SEInvalidInferenceConfigException):
    """Exception raised when an invalid ``enabled`` is provided."""


class SEInferenceConfigInvalidTimeoutS(SEInvalidInferenceConfigException):
    """Exception raised when an invalid ``timeout-s`` is provided."""
