from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPullRequestWatchException(SEInvalidModelException):
    """Exception raised when an invalid PullRequestWatch is provided."""


class SEPullRequestWatchDuplicateComment(SEInvalidPullRequestWatchException):
    """Exception raised when two comments share an id."""


class SEPullRequestWatchInvalidAutomerge(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``automerge`` is provided."""


class SEPullRequestWatchInvalidBase(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``base`` is provided."""


class SEPullRequestWatchInvalidChecks(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEPullRequestWatchInvalidComments(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``comments`` is provided."""


class SEPullRequestWatchInvalidDraft(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``draft`` is provided."""


class SEPullRequestWatchInvalidFailedChecks(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``failed_checks`` is provided."""


class SEPullRequestWatchInvalidHead(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``head`` is provided."""


class SEPullRequestWatchInvalidHeadSha(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``head_sha`` is provided."""


class SEPullRequestWatchInvalidMerge(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``merge`` is provided."""


class SEPullRequestWatchInvalidNumber(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``number`` is provided."""


class SEPullRequestWatchInvalidReadAt(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``read_at`` is provided."""


class SEPullRequestWatchInvalidReview(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``review`` is provided."""


class SEPullRequestWatchInvalidRound(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``round`` is provided."""


class SEPullRequestWatchInvalidTicket(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEPullRequestWatchInvalidTitle(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``title`` is provided."""


class SEPullRequestWatchInvalidUrl(SEInvalidPullRequestWatchException):
    """Exception raised when an invalid ``url`` is provided."""


class SEPullRequestWatchRoundUnknownComment(SEInvalidPullRequestWatchException):
    """Exception raised when the round names a comment the watch does not hold."""
