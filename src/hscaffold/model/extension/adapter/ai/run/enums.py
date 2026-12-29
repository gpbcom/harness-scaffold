from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentKind(StrEnum):
    """Kind of agent a run is for, which fixes its tier and its tools.

    Attributes:
        CONVENTION_ANALYST: Infers the code conventions.
        DATA_MODELLER: Drafts the data model.
        DOC_WRITER: Writes the documents beside the code.
        EFFICIENCY_ANALYST: Analyses the efficiency of a phase.
        EXPLAINER: Writes the explanation of a ticket.
        FRONTEND_IMPLEMENTER: Implements front-end tasks.
        IMPLEMENTER: Implements code tasks.
        INTEGRATOR: Integrates the hand-offs of the tasks.
        INTERVIEWER: Facilitates the requirements interview.
        MOCKUP_DRAWER: Draws a mock-up.
        PERSONA_WRITER: Writes the QA personas.
        PLANNER: Plans a ticket.
        QA_TRIAGER: Triages a QA verdict.
        REVIEWER: Reviews a ticket.
        RUNNER: Runs fixed commands.
        SCENARIO_WRITER: Compiles the QA scenarios.
        SCREEN_DRAWER: Draws the specification of a screen.
        SCRIBE: Writes mechanical records.
        SPEC_JUDGE: Judges two statements or two pages.
        SPEC_REVIEWER: Reviews the specification pages of a topic.
        SPEC_WRITER: Writes the specification pages of a topic.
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
    SCREEN_DRAWER = "screen-drawer"
    MOCKUP_DRAWER = "mockup-drawer"
    SPEC_WRITER = "spec-writer"
    SPEC_REVIEWER = "spec-reviewer"
    SPEC_JUDGE = "spec-judge"
    DATA_MODELLER = "data-modeller"
    INTERVIEWER = "interviewer"
    PERSONA_WRITER = "persona-writer"
    SCENARIO_WRITER = "scenario-writer"
    QA_TRIAGER = "qa-triager"
    CONVENTION_ANALYST = "convention-analyst"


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
