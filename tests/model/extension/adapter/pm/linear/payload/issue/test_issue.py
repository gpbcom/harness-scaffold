from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.payload.issue.exception import (
    SEInvalidLinearIssuePayloadException,
    SELinearIssuePayloadInvalidIssue,
)
from hscaffold.model.extension.adapter.pm.linear.payload.issue.issue import LinearIssuePayload

VALID = {
    "success": True,
    "issue": {
        "id": "issue-1",
        "identifier": "ENG-12",
        "title": "Fix the login page",
        "description": None,
        "url": "https://linear.app/acme/issue/ENG-12",
        "priority": 2,
        "state": {"id": "state-1", "name": "Todo", "type": "unstarted"},
        "assignee": None,
        "project": None,
        "parent": None,
        "labels": {"nodes": []},
        "inverseRelations": {"nodes": []},
    },
}


class TestLinearIssuePayload:
    def test_defaults(self) -> None:
        payload = LinearIssuePayload.model_validate({"success": True})
        assert payload.issue is None
        with pytest.raises(ValidationError):
            LinearIssuePayload.model_validate({"issue": VALID["issue"]})

    def test_full_valid_construction(self) -> None:
        payload = LinearIssuePayload.model_validate(VALID)
        assert payload.success is True
        assert payload.issue is not None
        assert payload.issue.identifier == "ENG-12"

    def test_construction_by_field_name_gives_an_equal_model(self) -> None:
        payload = LinearIssuePayload.model_validate(VALID)
        assert LinearIssuePayload(success=True, issue=payload.issue) == payload

    def test_none_becomes_the_default(self) -> None:
        assert LinearIssuePayload.model_validate({**VALID, "issue": None}).issue is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issue", "text", SELinearIssuePayloadInvalidIssue),
            ("issue", 3, SELinearIssuePayloadInvalidIssue),
            ("issue", True, SELinearIssuePayloadInvalidIssue),
            ("issue", [], SELinearIssuePayloadInvalidIssue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssuePayload.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssuePayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssuePayloadException, ValidationError)):
            LinearIssuePayload.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        payload = LinearIssuePayload.model_validate(VALID)
        assert set(payload.model_dump()) == {"success", "issue"}
        assert LinearIssuePayload.model_validate(payload.model_dump()) == payload
        assert LinearIssuePayload.model_validate_json(payload.model_dump_json()) == payload

    def test_the_model_is_frozen(self) -> None:
        payload = LinearIssuePayload.model_validate(VALID)
        with pytest.raises(ValidationError):
            payload.issue = None
