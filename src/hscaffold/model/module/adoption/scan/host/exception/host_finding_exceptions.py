from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHostFindingException(SEInvalidModelException):
    """Exception raised when an invalid HostFinding is provided."""


class SEHostFindingInvalidAdapterId(SEInvalidHostFindingException):
    """Exception raised when an invalid ``adapter_id`` is provided."""


class SEHostFindingInvalidAdapterName(SEInvalidHostFindingException):
    """Exception raised when an invalid ``adapter_name`` is provided."""


class SEHostFindingInvalidAddress(SEInvalidHostFindingException):
    """Exception raised when an invalid ``address`` is provided."""


class SEHostFindingInvalidRemote(SEInvalidHostFindingException):
    """Exception raised when an invalid ``remote`` is provided."""
