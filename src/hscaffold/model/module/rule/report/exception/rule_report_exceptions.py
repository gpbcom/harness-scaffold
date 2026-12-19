from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleReportException(SEInvalidModelException):
    """Exception raised when an invalid RuleReport is provided."""


class SERuleReportInvalidBacklogs(SEInvalidRuleReportException):
    """Exception raised when an invalid ``backlogs`` is provided."""


class SERuleReportInvalidBudget(SEInvalidRuleReportException):
    """Exception raised when an invalid ``budget`` is provided."""


class SERuleReportInvalidDefinitions(SEInvalidRuleReportException):
    """Exception raised when an invalid ``definitions`` is provided."""


class SERuleReportInvalidEntries(SEInvalidRuleReportException):
    """Exception raised when an invalid ``entries`` is provided."""


class SERuleReportInvalidFindings(SEInvalidRuleReportException):
    """Exception raised when an invalid ``findings`` is provided."""


class SERuleReportInvalidPageCount(SEInvalidRuleReportException):
    """Exception raised when an invalid ``page_count`` is provided."""


class SERuleReportInvalidQuestions(SEInvalidRuleReportException):
    """Exception raised when an invalid ``questions`` is provided."""


class SERuleReportInvalidRegistry(SEInvalidRuleReportException):
    """Exception raised when an invalid ``registry`` is provided."""


class SERuleReportInvalidRegistryPath(SEInvalidRuleReportException):
    """Exception raised when an invalid ``registry_path`` is provided."""


class SERuleReportInvalidStatementLinesMax(SEInvalidRuleReportException):
    """Exception raised when an invalid ``statement_lines_max`` is provided."""
