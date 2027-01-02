from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketFactsException(SEInvalidModelException):
    """Exception raised when an invalid TicketFacts is provided."""


class SETicketFactsInvalidAgentTimeS(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``agent_time_s`` is provided."""


class SETicketFactsInvalidApprovalToStart(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``approval_to_start_s`` is provided."""


class SETicketFactsInvalidCalls(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``calls`` is provided."""


class SETicketFactsInvalidCost(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``cost`` is provided."""


class SETicketFactsInvalidDone(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``done`` is provided."""


class SETicketFactsInvalidEvents(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``events`` is provided."""


class SETicketFactsInvalidHeldReasons(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``held_reasons`` is provided."""


class SETicketFactsInvalidPullRequestOpenS(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``pull_request_open_s`` is provided."""


class SETicketFactsInvalidTicket(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SETicketFactsInvalidTokens(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``tokens`` is provided."""


class SETicketFactsInvalidUntrustedRuns(SEInvalidTicketFactsException):
    """Exception raised when an invalid ``untrusted_runs`` is provided."""
