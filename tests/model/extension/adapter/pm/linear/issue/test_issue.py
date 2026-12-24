from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.issue.exception import (
    SEInvalidLinearIssueException,
    SELinearIssueInvalidAssignee,
    SELinearIssueInvalidDescription,
    SELinearIssueInvalidId,
    SELinearIssueInvalidIdentifier,
    SELinearIssueInvalidInverseRelations,
    SELinearIssueInvalidLabels,
    SELinearIssueInvalidParent,
    SELinearIssueInvalidPriority,
    SELinearIssueInvalidProject,
    SELinearIssueInvalidState,
    SELinearIssueInvalidTitle,
    SELinearIssueInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue

VALID = {
    "id": "issue-1",
    "identifier": "ENG-12",
    "title": "Fix the login page",
    "description": "The body\n\nfingerprint: abc123",
    "url": "https://linear.app/acme/issue/ENG-12",
    "priority": 2,
    "state": {"id": "state-1", "name": "Todo", "type": "unstarted"},
    "assignee": {"id": "user-1", "name": "Ada Lovelace", "displayName": "ada", "email": "ada@example.com"},
    "project": {"id": "project-1", "name": "P1", "state": "started"},
    "parent": {"id": "issue-0", "title": "Sign-in"},
    "labels": {"nodes": [{"id": "label-1", "name": "bug"}]},
    "inverseRelations": {"nodes": [{"type": "blocks", "issue": {"id": "issue-2", "title": "Set up SSO"}}]},
}
OPTIONAL = ("description", "assignee", "project", "parent")
REQUIRED = {
    "id": SELinearIssueInvalidId,
    "identifier": SELinearIssueInvalidIdentifier,
    "title": SELinearIssueInvalidTitle,
    "url": SELinearIssueInvalidUrl,
    "priority": SELinearIssueInvalidPriority,
    "state": SELinearIssueInvalidState,
    "labels": SELinearIssueInvalidLabels,
    "inverseRelations": SELinearIssueInvalidInverseRelations,
}


class TestLinearIssue:
    def test_defaults(self) -> None:
        issue = LinearIssue.model_validate({key: value for key, value in VALID.items() if key not in OPTIONAL})
        assert issue.description is None
        assert issue.assignee is None
        assert issue.project is None
        assert issue.parent is None
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                LinearIssue.model_validate(data)

    def test_full_valid_construction(self) -> None:
        issue = LinearIssue.model_validate(VALID)
        assert issue.id == "issue-1"
        assert issue.identifier == "ENG-12"
        assert issue.title == "Fix the login page"
        assert issue.description == VALID["description"]
        assert issue.url == "https://linear.app/acme/issue/ENG-12"
        assert issue.priority == 2.0
        assert isinstance(issue.priority, float)
        assert issue.state.type == "unstarted"
        assert issue.assignee is not None
        assert issue.assignee.display_name == "ada"
        assert issue.project is not None
        assert issue.project.name == "P1"
        assert issue.parent is not None
        assert issue.parent.title == "Sign-in"
        assert [label.name for label in issue.labels.nodes] == ["bug"]
        assert [(node.type, node.issue.id) for node in issue.inverse_relations.nodes] == [("blocks", "issue-2")]

    def test_construction_by_field_name_gives_an_equal_model(self) -> None:
        issue = LinearIssue.model_validate(VALID)
        by_name = LinearIssue(
            id=issue.id,
            identifier=issue.identifier,
            title=issue.title,
            description=issue.description,
            url=issue.url,
            priority=issue.priority,
            state=issue.state,
            assignee=issue.assignee,
            project=issue.project,
            parent=issue.parent,
            labels=issue.labels,
            inverse_relations=issue.inverse_relations,
        )
        assert by_name == issue

    @pytest.mark.parametrize("field", ["id", "identifier", "title", "url"])
    def test_a_string_is_stripped(self, field: str) -> None:
        issue = LinearIssue.model_validate({**VALID, field: "  value  "})
        assert issue.model_dump()[field] == "value"

    @pytest.mark.parametrize("description", ["", "   ", "  body\n"])
    def test_the_description_is_kept_unchanged(self, description: str) -> None:
        assert LinearIssue.model_validate({**VALID, "description": description}).description == description

    def test_none_becomes_the_default(self) -> None:
        for field in OPTIONAL:
            assert LinearIssue.model_validate({**VALID, field: None}).model_dump()[field] is None
        for field, exception in REQUIRED.items():
            with pytest.raises(exception):
                LinearIssue.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SELinearIssueInvalidId),
            ("id", "   ", SELinearIssueInvalidId),
            ("id", 3, SELinearIssueInvalidId),
            ("identifier", "", SELinearIssueInvalidIdentifier),
            ("identifier", "   ", SELinearIssueInvalidIdentifier),
            ("identifier", 3, SELinearIssueInvalidIdentifier),
            ("title", "", SELinearIssueInvalidTitle),
            ("title", "   ", SELinearIssueInvalidTitle),
            ("title", 3, SELinearIssueInvalidTitle),
            ("description", 3, SELinearIssueInvalidDescription),
            ("description", True, SELinearIssueInvalidDescription),
            ("description", ["body"], SELinearIssueInvalidDescription),
            ("url", "", SELinearIssueInvalidUrl),
            ("url", "   ", SELinearIssueInvalidUrl),
            ("url", 3, SELinearIssueInvalidUrl),
            ("priority", True, SELinearIssueInvalidPriority),
            ("priority", False, SELinearIssueInvalidPriority),
            ("priority", "2", SELinearIssueInvalidPriority),
            ("priority", [2], SELinearIssueInvalidPriority),
            ("state", "Todo", SELinearIssueInvalidState),
            ("state", 3, SELinearIssueInvalidState),
            ("assignee", "ada", SELinearIssueInvalidAssignee),
            ("assignee", 3, SELinearIssueInvalidAssignee),
            ("project", "P1", SELinearIssueInvalidProject),
            ("project", 3, SELinearIssueInvalidProject),
            ("parent", "issue-0", SELinearIssueInvalidParent),
            ("parent", 3, SELinearIssueInvalidParent),
            ("labels", "bug", SELinearIssueInvalidLabels),
            ("labels", [], SELinearIssueInvalidLabels),
            ("inverseRelations", "blocks", SELinearIssueInvalidInverseRelations),
            ("inverseRelations", [], SELinearIssueInvalidInverseRelations),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssue.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueException, ValidationError)):
            LinearIssue.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        issue = LinearIssue.model_validate(VALID)
        assert set(issue.model_dump()) == set(VALID)
        assert LinearIssue.model_validate(issue.model_dump()) == issue
        assert LinearIssue.model_validate_json(issue.model_dump_json()) == issue

    def test_the_model_is_frozen(self) -> None:
        issue = LinearIssue.model_validate(VALID)
        with pytest.raises(ValidationError):
            issue.title = "x"
