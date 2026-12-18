from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ContractName(StrEnum):
    """Name of one contract of the QA fleet.

    Attributes:
        BUG_REPORT: The bug report of a persona.
        PERSONA: The description of a persona.
        RELEASE_EVENT: One event of a release run.
        RELEASE_MANIFEST: The manifest of a release.
        RELEASE_VERDICT: The verdict of a whole release.
        SCENARIO: One scenario a persona plays.
        VERDICT: The verdict of one persona.
    """

    BUG_REPORT = "bug-report"
    PERSONA = "persona"
    RELEASE_EVENT = "release-event"
    RELEASE_MANIFEST = "release-manifest"
    RELEASE_VERDICT = "release-verdict"
    SCENARIO = "scenario"
    VERDICT = "verdict"


@unique
class FindingKind(StrEnum):
    """Kind of one finding of a persona.

    Attributes:
        BUG: The product does not do what the specifications say.
        USABILITY_ISSUE: The product does it, but a persona struggles.
        AMBIGUITY: The specifications leave the behaviour open.
        TEST_DEFECT: The test itself is wrong.
        NOT_YET_DELIVERED: The feature is not delivered yet.
    """

    BUG = "bug"
    USABILITY_ISSUE = "usability-issue"
    AMBIGUITY = "ambiguity"
    TEST_DEFECT = "test-defect"
    NOT_YET_DELIVERED = "not-yet-delivered"


@unique
class Impact(StrEnum):
    """Impact of a finding on the persona.

    Attributes:
        LOW: A small inconvenience.
        MEDIUM: A noticeable obstacle.
        HIGH: A serious obstacle.
    """

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@unique
class PersonaVerdict(StrEnum):
    """Verdict of one persona on the product.

    Attributes:
        USABLE: The persona does its work without trouble.
        USABLE_WITH_WORKAROUNDS: The persona does its work, but needs workarounds.
        NOT_USABLE: The persona cannot do its work.
        NOT_APPLICABLE: The product has nothing for this persona yet.
    """

    USABLE = "usable"
    USABLE_WITH_WORKAROUNDS = "usable-with-workarounds"
    NOT_USABLE = "not-usable"
    NOT_APPLICABLE = "not-applicable"


@unique
class ReleaseStatus(StrEnum):
    """Status of a release after its QA run.

    Attributes:
        PASS: Every persona passed.
        PASS_WITH_FINDINGS: The release passed, with findings left open.
        BLOCKED: A finding blocks the release.
        ABORTED: The run stopped before its end.
    """

    PASS = "pass"
    PASS_WITH_FINDINGS = "pass-with-findings"
    BLOCKED = "blocked"
    ABORTED = "aborted"


@unique
class Severity(StrEnum):
    """Severity of a bug, from the most to the least serious.

    Attributes:
        S1: The product is unusable or data is lost.
        S2: A main flow is broken.
        S3: A secondary flow is broken.
        S4: A cosmetic defect.
    """

    S1 = "S1"
    S2 = "S2"
    S3 = "S3"
    S4 = "S4"


@unique
class Surface(StrEnum):
    """Surface of the product a persona uses.

    Attributes:
        GUI: The graphical interface.
        API: The programming interface.
        CLI: The command line.
    """

    GUI = "gui"
    API = "api"
    CLI = "cli"
