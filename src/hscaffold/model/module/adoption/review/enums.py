from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ReviewAction(StrEnum):
    """An action the person takes on a rule during the review (UC-F2-06).

    Attributes:
        CONFIRM: Keep the rule as proposed.
        CONFIRM_GROUP: Keep every rule of the group as proposed.
        DETAILS: Show where the rule comes from.
        EDIT: Change the statement of the rule.
        QUIT: Leave the review.
        REJECT: Refuse the rule.
        SKIP: Leave the rule undecided for now.
        SUMMARY: Show the state of the review.
    """

    CONFIRM = "confirm"
    CONFIRM_GROUP = "confirm-group"
    DETAILS = "details"
    EDIT = "edit"
    QUIT = "quit"
    REJECT = "reject"
    SKIP = "skip"
    SUMMARY = "summary"


@unique
class ReviewGroup(StrEnum):
    """A group the rules of the review are presented in.

    Attributes:
        AI_TOOL: The rules of the instructions files of AI coding tools.
        INFERRED: The rules an agent inferred from the code.
        LINTER: The rules of linter and formatter configurations.
        PIPELINE: The rules of CI pipelines, hooks and branch protection.
    """

    AI_TOOL = "ai-tool"
    INFERRED = "inferred"
    LINTER = "linter"
    PIPELINE = "pipeline"
