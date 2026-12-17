from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReasoningSettingException(SEInvalidModelException):
    """Exception raised when an invalid ReasoningSetting is provided."""


class SEReasoningSettingInvalidKind(SEInvalidReasoningSettingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEReasoningSettingInvalidLevel(SEInvalidReasoningSettingException):
    """Exception raised when an invalid ``level`` is provided."""


class SEReasoningSettingInvalidValue(SEInvalidReasoningSettingException):
    """Exception raised when an invalid ``value`` is provided."""
