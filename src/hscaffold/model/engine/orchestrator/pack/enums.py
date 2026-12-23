from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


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
