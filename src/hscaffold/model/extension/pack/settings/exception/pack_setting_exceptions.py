from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackSettingException(SEInvalidModelException):
    """Exception raised when an invalid PackSetting is provided."""


class SEPackSettingInvalidCommand(SEInvalidPackSettingException):
    """Exception raised when an invalid ``command`` is provided."""


class SEPackSettingInvalidFile(SEInvalidPackSettingException):
    """Exception raised when an invalid ``file`` is provided."""


class SEPackSettingInvalidKey(SEInvalidPackSettingException):
    """Exception raised when an invalid ``key`` is provided."""


class SEPackSettingInvalidLine(SEInvalidPackSettingException):
    """Exception raised when an invalid ``line`` is provided."""


class SEPackSettingInvalidStatement(SEInvalidPackSettingException):
    """Exception raised when an invalid ``statement`` is provided."""


class SEPackSettingInvalidTool(SEInvalidPackSettingException):
    """Exception raised when an invalid ``tool`` is provided."""
