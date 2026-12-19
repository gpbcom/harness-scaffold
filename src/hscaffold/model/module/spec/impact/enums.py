from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecCitationKind(StrEnum):
    """Kind of the file a specification ID is cited in.

    Attributes:
        FILE: A file that is neither a page, a task, a test nor a ticket.
        PAGE: A page of the specifications.
        TASK: A task of a plan.
        TEST: A test.
        TICKET: A ticket.
    """

    FILE = "file"
    PAGE = "page"
    TASK = "task"
    TEST = "test"
    TICKET = "ticket"


@unique
class SpecImpactFormat(StrEnum):
    """Format of the report of ``hscaffold spec impact``.

    Attributes:
        JSON: The report as JSON.
        TEXT: The report as plain text.
    """

    JSON = "json"
    TEXT = "text"
