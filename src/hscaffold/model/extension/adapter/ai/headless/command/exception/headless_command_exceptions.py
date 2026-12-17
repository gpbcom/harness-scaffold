from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHeadlessCommandException(SEInvalidModelException):
    """Exception raised when an invalid HeadlessCommand is provided."""


class SEHeadlessCommandInvalidArguments(SEInvalidHeadlessCommandException):
    """Exception raised when invalid ``arguments`` are provided."""


class SEHeadlessCommandInvalidEnvironment(SEInvalidHeadlessCommandException):
    """Exception raised when an invalid ``environment`` is provided."""


class SEHeadlessCommandInvalidStdinText(SEInvalidHeadlessCommandException):
    """Exception raised when an invalid ``stdin_text`` is provided."""


class SEHeadlessCommandInvalidWorkingFolder(SEInvalidHeadlessCommandException):
    """Exception raised when an invalid ``working_folder`` is provided."""
