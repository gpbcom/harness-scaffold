from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class WatchReason(StrEnum):
    """Why the board watch treats a comment or a pull request as it does (UC-F6-08, BR-F6-08).

    Attributes:
        CHOICE: The comment leaves a choice to make.
        CLASSIFIER_FAILED: The classifier gave no answer.
        DIFF_UNREADABLE: The diff of the pull request cannot be read.
        DISAGREEMENT: The comment disagrees with the change.
        DRAFT: The pull request is a draft.
        NOT_ALLOWED: Its author may not ask for changes.
        NOT_ON_THE_DIFF: The comment is not on the diff.
        NOT_THE_PERSONS_TICKET: The ticket is not the person's.
        NO_CHANGE: The comment asks for no change.
        NO_TICKET: The pull request has no ticket.
        ONE_CHANGE: The comment asks for one change.
        OWN_ANSWER: The engine wrote the comment.
        PENDING: Nothing is decided yet.
        PROTECTED_FILE: The comment is on a protected file.
        QUESTION: The comment asks a question.
        RESERVED_ACTION: The comment asks for a reserved action.
        SEVERAL_CHANGES: The comment asks for several changes.
        TOO_MANY_COMMENTS: The pull request has too many comments.
    """

    CHOICE = "choice"
    CLASSIFIER_FAILED = "classifier-failed"
    DIFF_UNREADABLE = "diff-unreadable"
    DISAGREEMENT = "disagreement"
    DRAFT = "draft"
    NOT_ALLOWED = "not-allowed"
    NOT_ON_THE_DIFF = "not-on-the-diff"
    NOT_THE_PERSONS_TICKET = "not-the-persons-ticket"
    NO_CHANGE = "no-change"
    NO_TICKET = "no-ticket"
    ONE_CHANGE = "one-change"
    OWN_ANSWER = "own-answer"
    PENDING = "pending"
    PROTECTED_FILE = "protected-file"
    QUESTION = "question"
    RESERVED_ACTION = "reserved-action"
    SEVERAL_CHANGES = "several-changes"
    TOO_MANY_COMMENTS = "too-many-comments"
