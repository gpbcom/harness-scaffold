from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class NotifyEvent(StrEnum):
    """A moment of a ticket or a run that needs the person.

    Attributes:
        CHECKS_FAILED: The checks of a ticket failed.
        CODE_TO_REVIEW: The code of a ticket waits for the person's review.
        COMMENTS_REPORTED: Review comments were reported.
        FIX_PLAN_TO_APPROVE: The plan of a fix waits for approval.
        FIX_PUSHED: A fix was pushed.
        FIX_TO_REVIEW: A fix waits for the person's review.
        PLAN_TO_APPROVE: A plan waits for approval.
        RUN_CAPPED: A run reached its cap.
        RUN_DEADLOCKED: A run can no longer progress.
        RUN_FAILED: A run failed.
        RUN_STOPPED: A run stopped.
        TOOL_NEEDS_INPUT: An AI coding tool waits for input.
    """

    CHECKS_FAILED = "checks-failed"
    CODE_TO_REVIEW = "code-to-review"
    COMMENTS_REPORTED = "comments-reported"
    FIX_PLAN_TO_APPROVE = "fix-plan-to-approve"
    FIX_PUSHED = "fix-pushed"
    FIX_TO_REVIEW = "fix-to-review"
    PLAN_TO_APPROVE = "plan-to-approve"
    RUN_CAPPED = "run-capped"
    RUN_DEADLOCKED = "run-deadlocked"
    RUN_FAILED = "run-failed"
    RUN_STOPPED = "run-stopped"
    TOOL_NEEDS_INPUT = "tool-needs-input"


@unique
class NotifySinkKind(StrEnum):
    """The way a sink tells the person.

    Attributes:
        COMMAND: A command run on the machine.
        WEBHOOK: A request sent to a webhook.
    """

    COMMAND = "command"
    WEBHOOK = "webhook"
