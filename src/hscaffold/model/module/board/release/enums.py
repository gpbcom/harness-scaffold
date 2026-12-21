from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ChangeKind(StrEnum):
    """The kind of a change a release carries.

    Attributes:
        BUGFIX: A change made on a ``bugfix/`` branch.
        FEATURE: A change made on a ``feature/`` branch.
        HOTFIX: A change made on a ``hotfix/`` branch.
        OTHER: A change on no branch of a known kind.
        RELEASE: A change made on a ``release/`` branch.
    """

    BUGFIX = "bugfix"
    FEATURE = "feature"
    HOTFIX = "hotfix"
    OTHER = "other"
    RELEASE = "release"


@unique
class ReleaseOutcome(StrEnum):
    """The verdict of a release's suites.

    Attributes:
        FAILED: At least one suite failed.
        PASSED: Every suite passed.
    """

    FAILED = "failed"
    PASSED = "passed"


@unique
class ReleaseState(StrEnum):
    """Where a release is in its course.

    Attributes:
        FAILED: The release stopped on a failure.
        MERGED: The release branch is merged into the main branch.
        PUBLISHED: The release is published.
        REQUESTED: The release is asked for and has not started.
        RETURNED: The release branch is brought back into the development branch.
        TAGGED: The release is tagged.
        TESTING: The suites are running.
        WRITTEN: The notes and the report are written.
    """

    FAILED = "failed"
    MERGED = "merged"
    PUBLISHED = "published"
    REQUESTED = "requested"
    RETURNED = "returned"
    TAGGED = "tagged"
    TESTING = "testing"
    WRITTEN = "written"
