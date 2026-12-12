from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentKind(StrEnum):
    """Kind of agent a run is for, which fixes its tier and its tools.

    Attributes:
        DOC_WRITER: Writes the documents beside the code.
        EFFICIENCY_ANALYST: Analyses the efficiency of a phase.
        EXPLAINER: Writes the explanation of a ticket.
        FRONTEND_IMPLEMENTER: Implements front-end tasks.
        IMPLEMENTER: Implements code tasks.
        INTEGRATOR: Integrates the hand-offs of the tasks.
        PLANNER: Plans a ticket.
        REVIEWER: Reviews a ticket.
        RUNNER: Runs fixed commands.
        SCRIBE: Writes mechanical records.
        TEST_WRITER: Writes the tests first.
        TICKET_WRITER: Writes a ticket.
        VERIFIER: Verifies a result.
    """

    PLANNER = "planner"
    REVIEWER = "reviewer"
    EFFICIENCY_ANALYST = "efficiency-analyst"
    IMPLEMENTER = "implementer"
    TEST_WRITER = "test-writer"
    FRONTEND_IMPLEMENTER = "frontend-implementer"
    INTEGRATOR = "integrator"
    TICKET_WRITER = "ticket-writer"
    EXPLAINER = "explainer"
    DOC_WRITER = "doc-writer"
    SCRIBE = "scribe"
    VERIFIER = "verifier"
    RUNNER = "runner"


@unique
class AgentStatus(StrEnum):
    """Status an agent run ends with.

    Attributes:
        BLOCKED: The agent could not go on and says what blocks it.
        DONE: The agent did its task.
        FAILED: The agent failed.
    """

    DONE = "done"
    BLOCKED = "blocked"
    FAILED = "failed"


@unique
class AgentTier(StrEnum):
    """Capability tier an agent run is asked for, mapped to a model by each adapter.

    Attributes:
        LIGHT: The cheapest tier, for mechanical work.
        MID: The middle tier, for most coding work.
        STRONG: The most capable tier, for planning and review.
    """

    STRONG = "strong"
    MID = "mid"
    LIGHT = "light"


@unique
class AgentTool(StrEnum):
    """Generic tool an agent run may be allowed to use, mapped to each AI tool's own names by its adapter.

    Attributes:
        EDIT: Change part of an existing file.
        READ: Read a file.
        SEARCH: Search files by name or content.
        SHELL: Run a shell command.
        WRITE: Write a whole file.
    """

    READ = "read"
    SEARCH = "search"
    EDIT = "edit"
    WRITE = "write"
    SHELL = "shell"
