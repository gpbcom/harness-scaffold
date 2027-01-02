from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CardCheck(StrEnum):
    """What the board showed for a carried ticket (UC-F2-10).

    Attributes:
        FOUND: One card.
        MISSING: No card.
        NOT_CHECKED: The board was not reachable or not configured.
        SEVERAL: Two cards or more.
    """

    FOUND = "found"
    MISSING = "missing"
    NOT_CHECKED = "not-checked"
    SEVERAL = "several"


@unique
class CarrySource(StrEnum):
    """The harness a ticket is carried over from.

    Attributes:
        BOOTSTRAP: This repository's bootstrap harness, ``.claude/scripts/bootstrap_harness/``.
        ERP: SimpleERP's ``erp_harness``, ``.claude/scripts/erp_harness/``.
    """

    BOOTSTRAP = "bootstrap"
    ERP = "erp"


@unique
class CarryStage(StrEnum):
    """Where an open ticket of the other harness stands.

    Attributes:
        NOT_PLANNED: No plan is written yet.
        AWAITING_APPROVAL: The plan waits for the person's approval.
        APPROVED: The plan is approved.
        STOPPED: A run started and stopped before the end.
        CODE_REVIEW: The code waits for the person's review.
        PUSH_APPROVED: The person approved the push.
        PULL_REQUEST: A pull request is open.
    """

    NOT_PLANNED = "not-planned"
    AWAITING_APPROVAL = "awaiting-approval"
    APPROVED = "approved"
    STOPPED = "stopped"
    CODE_REVIEW = "code-review"
    PUSH_APPROVED = "push-approved"
    PULL_REQUEST = "pull-request"


@unique
class DoneCheck(StrEnum):
    """Whether a carried ticket is done, as the board and Git settled it (TKT-23).

    Attributes:
        DONE: Merged on origin/develop or its issue closed.
        NOT_CHECKED: Neither the board nor Git settled it.
        OPEN: At least one check says it is not done, and none says it is.
    """

    DONE = "done"
    NOT_CHECKED = "not-checked"
    OPEN = "open"
