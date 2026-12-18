from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ScenarioKind(StrEnum):
    """Kind of one scenario.

    Attributes:
        RULE: The scenario checks one business rule.
        JOURNEY: The scenario follows a whole journey of a persona.
        UX: The scenario judges how the product feels to use.
        UPGRADE: The scenario checks an upgrade from the previous release.
    """

    RULE = "rule"
    JOURNEY = "journey"
    UX = "ux"
    UPGRADE = "upgrade"


@unique
class ScenarioOracle(StrEnum):
    """How the outcome of a scenario is judged.

    Attributes:
        EXACT: The outcome equals an expected value.
        INVARIANT: A property holds before and after.
        STATE: The state of the product is the expected one.
        PERMISSION: The right is granted or refused as expected.
        DOCUMENT: A produced document holds the expected content.
        JUDGE: A judge reads the outcome, for ``ux`` scenarios only.
    """

    EXACT = "exact"
    INVARIANT = "invariant"
    STATE = "state"
    PERMISSION = "permission"
    DOCUMENT = "document"
    JUDGE = "judge"


@unique
class ScenarioStatus(StrEnum):
    """Status of one scenario in its life.

    Attributes:
        DRAFT: The scenario is being written.
        CANDIDATE: The scenario waits for its acceptance.
        ACCEPTED: The scenario is accepted and runs through its script.
        RETIRED: The scenario no longer runs.
    """

    DRAFT = "draft"
    CANDIDATE = "candidate"
    ACCEPTED = "accepted"
    RETIRED = "retired"
