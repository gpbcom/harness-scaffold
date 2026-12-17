from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSetupSummaryException(SEInvalidModelException):
    """Exception raised when an invalid SetupSummary is provided."""


class SESetupSummaryInvalidAnswers(SEInvalidSetupSummaryException):
    """Exception raised when an invalid ``answers`` is provided."""


class SESetupSummaryInvalidClashes(SEInvalidSetupSummaryException):
    """Exception raised when an invalid ``clashes`` is provided."""


class SESetupSummaryInvalidFolder(SEInvalidSetupSummaryException):
    """Exception raised when an invalid ``folder`` is provided."""


class SESetupSummaryInvalidGroups(SEInvalidSetupSummaryException):
    """Exception raised when an invalid ``groups`` is provided."""


class SESetupSummaryInvalidSkipped(SEInvalidSetupSummaryException):
    """Exception raised when an invalid ``skipped`` is provided."""


class SESetupSummaryInvalidWarnings(SEInvalidSetupSummaryException):
    """Exception raised when an invalid ``warnings`` is provided."""
