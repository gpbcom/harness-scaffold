from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScanResultException(SEInvalidModelException):
    """Exception raised when an invalid ScanResult is provided."""


class SEScanResultInvalidAiTools(SEInvalidScanResultException):
    """Exception raised when an invalid ``ai_tools`` is provided."""


class SEScanResultInvalidCiFiles(SEInvalidScanResultException):
    """Exception raised when an invalid ``ci_files`` is provided."""


class SEScanResultInvalidCodeOwners(SEInvalidScanResultException):
    """Exception raised when an invalid ``code_owners`` is provided."""


class SEScanResultInvalidDurationS(SEInvalidScanResultException):
    """Exception raised when an invalid ``duration_s`` is provided."""


class SEScanResultInvalidFrontEnds(SEInvalidScanResultException):
    """Exception raised when an invalid ``front_ends`` is provided."""


class SEScanResultInvalidGaps(SEInvalidScanResultException):
    """Exception raised when an invalid ``gaps`` is provided."""


class SEScanResultInvalidHooks(SEInvalidScanResultException):
    """Exception raised when an invalid ``hooks`` is provided."""


class SEScanResultInvalidHost(SEInvalidScanResultException):
    """Exception raised when an invalid ``host`` is provided."""


class SEScanResultInvalidLanguages(SEInvalidScanResultException):
    """Exception raised when an invalid ``languages`` is provided."""


class SEScanResultInvalidRoot(SEInvalidScanResultException):
    """Exception raised when an invalid ``root`` is provided."""


class SEScanResultInvalidSpecifications(SEInvalidScanResultException):
    """Exception raised when an invalid ``specifications`` is provided."""
