from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ReviewLens(StrEnum):
    """Lens a review looks through (REQ-T06-17, UC-F5-06).

    Attributes:
        SPECIFICATIONS: Whether the change does what the specifications say.
        TESTS: Whether the tests cover the change.
        SECURITY: Whether the change is secure.
        PERFORMANCE: Whether the change performs well enough.
        READABILITY: Whether the change is easy to read.
    """

    SPECIFICATIONS = "specifications"
    TESTS = "tests"
    SECURITY = "security"
    PERFORMANCE = "performance"
    READABILITY = "readability"


@unique
class StepKind(StrEnum):
    """Kind of step of a workflow pack that the engine's code knows (D43, REQ-T06-14).

    Attributes:
        COMMIT_AND_PUBLISH: Commits the work and publishes it.
        INTEGRATE_HANDOFFS: Integrates the hand-offs of the tasks.
        RUN_AGENT: Runs an agent.
        RUN_COMMAND: Runs a fixed command.
        RUN_GATE: Runs a gate.
        STOP_FOR_PERSON: Stops until the person acts.
    """

    RUN_AGENT = "run-agent"
    RUN_COMMAND = "run-command"
    INTEGRATE_HANDOFFS = "integrate-handoffs"
    RUN_GATE = "run-gate"
    STOP_FOR_PERSON = "stop-for-person"
    COMMIT_AND_PUBLISH = "commit-and-publish"
