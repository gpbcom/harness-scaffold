from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBugReportException(SEInvalidModelException):
    """Exception raised when an invalid BugReport is provided."""


class SEBugReportCredential(SEInvalidBugReportException):
    """Exception raised when a credential is found in the raw data."""


class SEBugReportFingerprintMismatch(SEInvalidBugReportException):
    """Exception raised when the prefix of ``fingerprint`` is not the one of ``kind``."""


class SEBugReportInvalidActual(SEInvalidBugReportException):
    """Exception raised when an invalid ``actual`` is provided."""


class SEBugReportInvalidEvidence(SEInvalidBugReportException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SEBugReportInvalidExpected(SEInvalidBugReportException):
    """Exception raised when an invalid ``expected`` is provided."""


class SEBugReportInvalidFingerprint(SEInvalidBugReportException):
    """Exception raised when an invalid ``fingerprint`` is provided."""


class SEBugReportInvalidImpact(SEInvalidBugReportException):
    """Exception raised when an invalid ``impact`` is provided."""


class SEBugReportInvalidIntermittent(SEInvalidBugReportException):
    """Exception raised when an invalid ``intermittent`` is provided."""


class SEBugReportInvalidKind(SEInvalidBugReportException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEBugReportInvalidOccurrences(SEInvalidBugReportException):
    """Exception raised when an invalid ``occurrences`` is provided."""


class SEBugReportInvalidPersona(SEInvalidBugReportException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEBugReportInvalidQuote(SEInvalidBugReportException):
    """Exception raised when an invalid ``quote`` is provided."""


class SEBugReportInvalidRemote(SEInvalidBugReportException):
    """Exception raised when an invalid ``remote`` is provided."""


class SEBugReportInvalidReplay(SEInvalidBugReportException):
    """Exception raised when an invalid ``replay`` is provided."""


class SEBugReportInvalidReplays(SEInvalidBugReportException):
    """Exception raised when an invalid ``replays`` is provided."""


class SEBugReportInvalidRuleRefs(SEInvalidBugReportException):
    """Exception raised when an invalid ``rule-refs`` is provided."""


class SEBugReportInvalidScenario(SEInvalidBugReportException):
    """Exception raised when an invalid ``scenario`` is provided."""


class SEBugReportInvalidScript(SEInvalidBugReportException):
    """Exception raised when an invalid ``script`` is provided."""


class SEBugReportInvalidSeverity(SEInvalidBugReportException):
    """Exception raised when an invalid ``severity`` is provided."""


class SEBugReportInvalidSpecRefs(SEInvalidBugReportException):
    """Exception raised when an invalid ``spec-refs`` is provided."""


class SEBugReportInvalidState(SEInvalidBugReportException):
    """Exception raised when an invalid ``state`` is provided."""


class SEBugReportInvalidSteps(SEInvalidBugReportException):
    """Exception raised when an invalid ``steps`` is provided."""


class SEBugReportNoImpact(SEInvalidBugReportException):
    """Exception raised when a usability issue has no ``impact``."""


class SEBugReportNoQuote(SEInvalidBugReportException):
    """Exception raised when a bug has no ``quote``."""


class SEBugReportNoScript(SEInvalidBugReportException):
    """Exception raised when a bug has no ``script``."""


class SEBugReportNoSeverity(SEInvalidBugReportException):
    """Exception raised when a bug has no ``severity``."""


class SEBugReportNoSpecRefs(SEInvalidBugReportException):
    """Exception raised when a bug has no ``spec-refs``."""


class SEBugReportReplayMismatch(SEInvalidBugReportException):
    """Exception raised when ``replay`` does not contain ``fingerprint``."""


class SEBugReportUnknownSpecRef(SEInvalidBugReportException):
    """Exception raised when a bug cites a specification ID that does not exist."""
