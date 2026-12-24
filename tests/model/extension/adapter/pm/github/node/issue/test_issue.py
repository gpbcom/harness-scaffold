from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.issue.exception import (
    SEInvalidIssueNodeException,
    SEIssueNodeInvalidAssignees,
    SEIssueNodeInvalidBody,
    SEIssueNodeInvalidClosed,
    SEIssueNodeInvalidId,
    SEIssueNodeInvalidLabels,
    SEIssueNodeInvalidMilestone,
    SEIssueNodeInvalidNumber,
    SEIssueNodeInvalidParent,
    SEIssueNodeInvalidProjectItems,
    SEIssueNodeInvalidTitle,
    SEIssueNodeInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from tests.model.extension.adapter.pm.github.helpers import a_label, a_placement, a_user, an_issue


class TestIssueNode:
    def test_defaults(self) -> None:
        optional = ("body", "milestone", "parent")
        data = {key: value for key, value in an_issue().items() if key not in optional}
        issue = IssueNode.model_validate(data)
        assert issue.body == ""
        assert issue.milestone is None
        assert issue.parent is None
        assert issue.project_items is None
        for missing in ("id", "number", "title", "url", "closed", "assignees", "labels"):
            partial = {key: value for key, value in an_issue().items() if key != missing}
            with pytest.raises(ValidationError):
                IssueNode.model_validate(partial)

    def test_full_valid_construction(self) -> None:
        data = {
            **an_issue(placed=True),
            "id": " issue-1 ",
            "title": " T1.01 First ticket ",
            "url": " https://github.com/octo-org/roadmap/issues/1 ",
        }
        issue = IssueNode.model_validate(data)
        assert issue.id == "issue-1"
        assert issue.number == 1
        assert issue.title == "T1.01 First ticket"
        assert issue.url == "https://github.com/octo-org/roadmap/issues/1"
        assert issue.body == "Body\n\n<!-- hscaffold-kind: ticket -->"
        assert issue.closed is False
        assert [user.login for user in issue.assignees.nodes] == ["octocat"]
        assert [label.name for label in issue.labels.nodes] == ["bug"]
        assert issue.milestone is not None
        assert issue.milestone.title == "M1"
        assert issue.parent is not None
        assert issue.parent.id == "issue-0"
        assert issue.project_items is not None
        assert [placement.id for placement in issue.project_items.nodes] == ["item-1"]

    @pytest.mark.parametrize("body", ["", "   ", "  indented\n\n"])
    def test_the_body_keeps_its_whitespace_and_may_be_empty(self, body: str) -> None:
        assert IssueNode.model_validate({**an_issue(), "body": body}).body == body

    def test_none_becomes_the_default(self) -> None:
        data = {**an_issue(), "body": None, "milestone": None, "parent": None, "projectItems": None}
        issue = IssueNode.model_validate(data)
        assert issue.body == ""
        assert issue.milestone is None
        assert issue.parent is None
        assert issue.project_items is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEIssueNodeInvalidId),
            ("number", SEIssueNodeInvalidNumber),
            ("title", SEIssueNodeInvalidTitle),
            ("url", SEIssueNodeInvalidUrl),
            ("closed", SEIssueNodeInvalidClosed),
            ("assignees", SEIssueNodeInvalidAssignees),
            ("labels", SEIssueNodeInvalidLabels),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            IssueNode.model_validate({**an_issue(), field: None})

    @pytest.mark.parametrize("field", ["milestone", "parent", "projectItems"])
    def test_an_empty_object_becomes_none(self, field: str) -> None:
        issue = IssueNode.model_validate({**an_issue(placed=True), field: {}})
        assert issue.model_dump()[field] is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEIssueNodeInvalidId),
            ("id", "   ", SEIssueNodeInvalidId),
            ("id", 3, SEIssueNodeInvalidId),
            ("number", 0, SEIssueNodeInvalidNumber),
            ("number", True, SEIssueNodeInvalidNumber),
            ("number", "1", SEIssueNodeInvalidNumber),
            ("title", "", SEIssueNodeInvalidTitle),
            ("title", "   ", SEIssueNodeInvalidTitle),
            ("title", 3, SEIssueNodeInvalidTitle),
            ("url", "", SEIssueNodeInvalidUrl),
            ("url", "   ", SEIssueNodeInvalidUrl),
            ("url", 3, SEIssueNodeInvalidUrl),
            ("body", 3, SEIssueNodeInvalidBody),
            ("body", [], SEIssueNodeInvalidBody),
            ("closed", 0, SEIssueNodeInvalidClosed),
            ("closed", "false", SEIssueNodeInvalidClosed),
            ("assignees", [], SEIssueNodeInvalidAssignees),
            ("assignees", "octocat", SEIssueNodeInvalidAssignees),
            ("labels", [], SEIssueNodeInvalidLabels),
            ("labels", "bug", SEIssueNodeInvalidLabels),
            ("milestone", [], SEIssueNodeInvalidMilestone),
            ("milestone", "M1", SEIssueNodeInvalidMilestone),
            ("parent", [], SEIssueNodeInvalidParent),
            ("parent", "issue-0", SEIssueNodeInvalidParent),
            ("projectItems", [], SEIssueNodeInvalidProjectItems),
            ("projectItems", "item-1", SEIssueNodeInvalidProjectItems),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            IssueNode.model_validate({**an_issue(), field: value})
        assert isinstance(raised.value, SEInvalidIssueNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "extra",
        [
            {"state": "OPEN"},
            {"assignees": {"nodes": [a_user()], "totalCount": 1}},
            {"assignees": {"nodes": [{**a_user(), "email": "a@example.com"}]}},
            {"labels": {"nodes": [{**a_label(), "color": "red"}]}},
            {"milestone": {"id": "milestone-1", "title": "M1", "number": 1, "state": "OPEN"}},
            {"parent": {"id": "issue-0", "title": "E1.1 Epic", "number": 2}},
            {"projectItems": {"nodes": [{**a_placement(), "type": "ISSUE"}]}},
        ],
    )
    def test_rejects_unknown_keys(self, extra: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            IssueNode.model_validate({**an_issue(), **extra})

    def test_round_trip(self) -> None:
        issue = IssueNode.model_validate(an_issue(placed=True))
        assert issue.model_dump() == an_issue(placed=True)
        assert IssueNode.model_validate(issue.model_dump()) == issue
        assert IssueNode.model_validate_json(issue.model_dump_json()) == issue

    def test_round_trip_without_project_items(self) -> None:
        issue = IssueNode.model_validate(an_issue())
        assert issue.model_dump() == {**an_issue(), "projectItems": None}
        assert IssueNode.model_validate(issue.model_dump()) == issue
