from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FindingSource(StrEnum):
    """Where a finding of the judge comes from.

    Attributes:
        AGENT: A persona agent reported it.
        SCRIPT: A deterministic script of a scenario found it.
    """

    AGENT = "agent"
    SCRIPT = "script"


@unique
class MissionOutcome(StrEnum):
    """How a persona's mission ended.

    Attributes:
        BLOCKED: The persona could not go on.
        FAILED: The persona did not reach the goal.
        PARTLY: The persona reached part of the goal.
        SUCCEEDED: The persona reached the goal.
    """

    BLOCKED = "blocked"
    FAILED = "failed"
    PARTLY = "partly"
    SUCCEEDED = "succeeded"


@unique
class RerunOutcome(StrEnum):
    """What the re-runs of a failed script showed.

    Attributes:
        FLAKY: The script passed on some attempts, with the same outcome each time it ran.
        INTERMITTENT: The script passed on some attempts, with outcomes that differ.
        REAL_FAILURE: The script failed on every attempt.
    """

    FLAKY = "flaky"
    INTERMITTENT = "intermittent"
    REAL_FAILURE = "real-failure"


@unique
class TriageStatus(StrEnum):
    """How the triage of a finding ended.

    Attributes:
        CLASSIFIED: The finding was classified.
        TRIAGE_FAILED: The triage could not classify the finding.
    """

    CLASSIFIED = "classified"
    TRIAGE_FAILED = "triage-failed"
