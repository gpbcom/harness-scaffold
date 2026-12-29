from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CommitVerdictReason(StrEnum):
    """Why the QA fleet lets the fix of one commit go on, or not.

    Attributes:
        ABORTED: The run stopped before its end.
        BLOCKED: A finding blocks the fix.
        DEGRADED: The run was degraded, so it cannot pass.
        KNOWN_FINDINGS: The run left only findings the baseline run already had.
        NEW_FINDING: The run found something the baseline run did not have.
        NOT_SET_UP: The fleet is not set up, so no run was made.
        PASS: Every persona passed.
    """

    ABORTED = "aborted"
    BLOCKED = "blocked"
    DEGRADED = "degraded"
    KNOWN_FINDINGS = "known-findings"
    NEW_FINDING = "new-finding"
    NOT_SET_UP = "not-set-up"
    PASS = "pass"
