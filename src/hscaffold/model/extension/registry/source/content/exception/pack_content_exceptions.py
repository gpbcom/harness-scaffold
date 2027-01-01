from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackContentException(SEInvalidModelException):
    """Exception raised when an invalid PackContent is provided."""


class SEPackContentInvalidHooks(SEInvalidPackContentException):
    """Exception raised when an invalid ``hooks`` is provided."""


class SEPackContentInvalidPin(SEInvalidPackContentException):
    """Exception raised when an invalid ``pin`` is provided."""


class SEPackContentInvalidServers(SEInvalidPackContentException):
    """Exception raised when an invalid ``servers`` is provided."""


class SEPackContentInvalidSkills(SEInvalidPackContentException):
    """Exception raised when an invalid ``skills`` is provided."""


class SEPackContentMixedKinds(SEInvalidPackContentException):
    """Exception raised when the items do not match the kind of the pin."""
