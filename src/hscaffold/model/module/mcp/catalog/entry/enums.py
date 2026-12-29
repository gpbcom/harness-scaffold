from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class McpOperation(StrEnum):
    """The read operations a tool of the MCP server may call.

    Attributes:
        BOARD_SHOW (str): Show the board.
        DOCTOR (str): Check the installation.
        PROGRESS_REPORT (str): Report the progress of a ticket.
        TICKET_STATUS (str): Read the status of a ticket.
    """

    BOARD_SHOW = "board-show"
    DOCTOR = "doctor"
    PROGRESS_REPORT = "progress-report"
    TICKET_STATUS = "ticket-status"
