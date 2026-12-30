from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHttpRequestException(SEInvalidModelException):
    """Base class of every exception raised while validating an HTTP request."""


class SEHttpRequestInvalidAddress(SEInvalidHttpRequestException):
    """Raised when the ``address`` of an HTTP request is invalid."""


class SEHttpRequestInvalidBody(SEInvalidHttpRequestException):
    """Raised when the ``body`` of an HTTP request is invalid."""


class SEHttpRequestInvalidHeaders(SEInvalidHttpRequestException):
    """Raised when the ``headers`` of an HTTP request are invalid."""


class SEHttpRequestInvalidMethod(SEInvalidHttpRequestException):
    """Raised when the ``method`` of an HTTP request is invalid."""


class SEHttpRequestInvalidTimeoutS(SEInvalidHttpRequestException):
    """Raised when the ``timeout_s`` of an HTTP request is invalid."""


class SEHttpRequestInvalidTrustEnv(SEInvalidHttpRequestException):
    """Raised when the ``trust_env`` of an HTTP request is invalid."""
