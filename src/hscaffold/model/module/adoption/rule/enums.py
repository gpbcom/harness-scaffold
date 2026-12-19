from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ExtractedRuleOrigin(StrEnum):
    """Kind of evidence an extracted rule comes from.

    Attributes:
        BRANCH_PROTECTION: A branch protection setting of the Git host.
        CI: A CI pipeline file.
        CODEOWNERS: A CODEOWNERS file.
        HOOK: A Git hook.
        INFERRED: Evidence an agent inferred from the code.
        INSTRUCTION: The instructions file of an AI coding tool.
        LINTER: The configuration of a linter or a formatter.
    """

    BRANCH_PROTECTION = "branch-protection"
    CI = "ci"
    CODEOWNERS = "codeowners"
    HOOK = "hook"
    INFERRED = "inferred"
    INSTRUCTION = "instruction"
    LINTER = "linter"


@unique
class ExtractedRuleStatus(StrEnum):
    """Where an extracted rule stands in the person's review.

    Attributes:
        CONFIRMED: The person kept the rule as extracted.
        EDITED: The person changed the statement.
        EXTRACTED: The rule was read from the project and not reviewed yet.
        PROPOSED: The rule was proposed by an agent.
        REJECTED: The person refused the rule.
    """

    CONFIRMED = "confirmed"
    EDITED = "edited"
    EXTRACTED = "extracted"
    PROPOSED = "proposed"
    REJECTED = "rejected"
