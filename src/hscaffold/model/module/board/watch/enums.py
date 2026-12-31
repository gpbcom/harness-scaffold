from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CommentOutcome(StrEnum):
    """What became of a comment of a watched pull request.

    Attributes:
        ANSWERED: A reply answers it.
        DECLINED: It is declined.
        FIXED: A fix is made.
        PENDING: Nothing is decided yet.
        PLANNED: A fix is planned.
        PUSHED: The fix is pushed.
        REPORTED: It is reported to the person.
    """

    ANSWERED = "answered"
    DECLINED = "declined"
    FIXED = "fixed"
    PENDING = "pending"
    PLANNED = "planned"
    PUSHED = "pushed"
    REPORTED = "reported"


@unique
class CommentVerdict(StrEnum):
    """How a comment of a watched pull request is classified.

    Attributes:
        NOT_ALLOWED: Its author may not ask for changes.
        NOT_SIMPLE: It asks for more than a simple change.
        OWN: The engine wrote it.
        SIMPLE: It asks for a simple change.
    """

    NOT_ALLOWED = "not-allowed"
    NOT_SIMPLE = "not-simple"
    OWN = "own"
    SIMPLE = "simple"


@unique
class GateDecision(StrEnum):
    """What the person decided at a gate of a pull request's fix round.

    Attributes:
        APPROVED: The person approved it.
        DECLINED: The person declined it.
        WAITING: The person has not decided yet.
    """

    APPROVED = "approved"
    DECLINED = "declined"
    WAITING = "waiting"


@unique
class MergeStatus(StrEnum):
    """Whether a watched pull request will merge, or what holds it.

    Attributes:
        BEHIND: Its branch is behind the base.
        CONFLICTS: Its branch conflicts with the base.
        NO_AUTOMERGE: It is not set to merge by itself.
        WAITS_FOR_APPROVAL: An approval is missing.
        WAITS_FOR_CHECKS: The checks have not passed.
        WILL_MERGE: Nothing holds it.
    """

    BEHIND = "behind"
    CONFLICTS = "conflicts"
    NO_AUTOMERGE = "no-automerge"
    WAITS_FOR_APPROVAL = "waits-for-approval"
    WAITS_FOR_CHECKS = "waits-for-checks"
    WILL_MERGE = "will-merge"


@unique
class RoundGate(StrEnum):
    """Where a fix round of a watched pull request stands.

    Attributes:
        CODE_REVIEW: It waits for the review of the code.
        PLAN_APPROVAL: It waits for the approval of its plan.
        PUSHING: Its changes are being pushed.
        QA_FLEET: The QA fleet is checking it.
        RUNNING: It is running.
        STOPPED: It stopped.
    """

    CODE_REVIEW = "code-review"
    PLAN_APPROVAL = "plan-approval"
    PUSHING = "pushing"
    QA_FLEET = "qa-fleet"
    RUNNING = "running"
    STOPPED = "stopped"
