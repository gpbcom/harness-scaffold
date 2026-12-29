from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.enums import (
    CheckState,
    GitAccountKind,
    GitCaller,
    GitHostCapability,
    PullRequestState,
    ReviewState,
)

PINNED = [
    (CheckState, ["failure", "pending", "success"]),
    (GitAccountKind, ["automation", "person"]),
    (GitCaller, ["agent", "person"]),
    (
        GitHostCapability,
        [
            "accounts",
            "automerge",
            "branch-protection",
            "check-status",
            "issue-forms",
            "labels",
            "pipeline",
            "pull-requests",
            "review-comments",
            "workflows",
        ],
    ),
    (PullRequestState, ["closed", "merged", "open"]),
    (ReviewState, ["approved", "changes-requested", "none"]),
]


class TestEnums:
    @pytest.mark.parametrize(("enum_class", "values"), PINNED)
    def test_each_enum_has_exactly_its_pinned_values(self, enum_class: Type[Enum], values: List[str]) -> None:
        assert sorted(member.value for member in enum_class) == values

    @pytest.mark.parametrize(
        ("enum_class", "names"),
        [
            (CheckState, ["FAILURE", "PENDING", "SUCCESS"]),
            (GitAccountKind, ["AUTOMATION", "PERSON"]),
            (GitCaller, ["AGENT", "PERSON"]),
            (
                GitHostCapability,
                [
                    "ACCOUNTS",
                    "AUTOMERGE",
                    "BRANCH_PROTECTION",
                    "CHECK_STATUS",
                    "ISSUE_FORMS",
                    "LABELS",
                    "PIPELINE",
                    "PULL_REQUESTS",
                    "REVIEW_COMMENTS",
                    "WORKFLOWS",
                ],
            ),
            (PullRequestState, ["CLOSED", "MERGED", "OPEN"]),
            (ReviewState, ["APPROVED", "CHANGES_REQUESTED", "NONE"]),
        ],
    )
    def test_each_enum_has_exactly_its_pinned_member_names(self, enum_class: Type[Enum], names: List[str]) -> None:
        assert sorted(enum_class.__members__) == names

    @pytest.mark.parametrize(("enum_class", "values"), PINNED)
    def test_every_value_is_kebab_case(self, enum_class: Type[Enum], values: List[str]) -> None:
        assert all("_" not in member.value and member.value == member.value.lower() for member in enum_class)

    @pytest.mark.parametrize(("enum_class", "values"), PINNED)
    def test_a_member_is_built_from_its_value(self, enum_class: Type[Enum], values: List[str]) -> None:
        for value in values:
            assert enum_class(value).value == value
