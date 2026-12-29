from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CheckState(StrEnum):
    """State of a check run on a Git host.

    Attributes:
        FAILURE: The check failed.
        PENDING: The check has not finished.
        SUCCESS: The check passed.
    """

    FAILURE = "failure"
    PENDING = "pending"
    SUCCESS = "success"


@unique
class GitAccountKind(StrEnum):
    """Kind of account on a Git host.

    Attributes:
        AUTOMATION: An account used by automation.
        PERSON: An account of a person.
    """

    AUTOMATION = "automation"
    PERSON = "person"


@unique
class GitCaller(StrEnum):
    """Who calls a Git host operation.

    Attributes:
        AGENT: An agent acting under its role.
        PERSON: A person.
    """

    AGENT = "agent"
    PERSON = "person"


@unique
class GitHostCapability(StrEnum):
    """Capability a Git host adapter may offer.

    Attributes:
        ACCOUNTS: Reading the accounts of the host.
        AUTOMERGE: Merging a pull request once its checks pass.
        BRANCH_PROTECTION: Protecting a branch.
        CHECK_STATUS: Reading the state of the checks.
        ISSUE_FORMS: Forms to open an issue.
        LABELS: Labelling pull requests and issues.
        PIPELINE: The continuous integration pipeline.
        PULL_REQUESTS: Pull requests.
        REVIEW_COMMENTS: Reading the review comments of a pull request and replying to them.
        WORKFLOWS: Workflow runs.
    """

    ACCOUNTS = "accounts"
    AUTOMERGE = "automerge"
    BRANCH_PROTECTION = "branch-protection"
    CHECK_STATUS = "check-status"
    ISSUE_FORMS = "issue-forms"
    LABELS = "labels"
    PIPELINE = "pipeline"
    PULL_REQUESTS = "pull-requests"
    REVIEW_COMMENTS = "review-comments"
    WORKFLOWS = "workflows"


@unique
class PullRequestState(StrEnum):
    """State of a pull request.

    Attributes:
        CLOSED: Closed without a merge.
        MERGED: Merged.
        OPEN: Open.
    """

    CLOSED = "closed"
    MERGED = "merged"
    OPEN = "open"


@unique
class ReviewState(StrEnum):
    """Review decision of a pull request.

    Attributes:
        APPROVED: The review approved the changes.
        CHANGES_REQUESTED: The review asked for changes.
        NONE: There is no review decision.
    """

    APPROVED = "approved"
    CHANGES_REQUESTED = "changes-requested"
    NONE = "none"
