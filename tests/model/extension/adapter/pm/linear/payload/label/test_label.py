from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.payload.label.exception import (
    SEInvalidLinearIssueLabelPayloadException,
    SELinearIssueLabelPayloadInvalidIssueLabel,
)
from hscaffold.model.extension.adapter.pm.linear.payload.label.label import LinearIssueLabelPayload

VALID = {
    "success": True,
    "issueLabel": {"id": "label-1", "name": "bug"},
}


class TestLinearIssueLabelPayload:
    def test_defaults(self) -> None:
        payload = LinearIssueLabelPayload.model_validate({"success": True})
        assert payload.issue_label is None
        with pytest.raises(ValidationError):
            LinearIssueLabelPayload.model_validate({"issueLabel": VALID["issueLabel"]})

    def test_full_valid_construction(self) -> None:
        payload = LinearIssueLabelPayload.model_validate(VALID)
        assert payload.success is True
        assert payload.issue_label is not None
        assert payload.issue_label.name == "bug"

    def test_construction_by_field_name_gives_an_equal_model(self) -> None:
        payload = LinearIssueLabelPayload.model_validate(VALID)
        assert LinearIssueLabelPayload(success=True, issue_label=payload.issue_label) == payload

    def test_none_becomes_the_default(self) -> None:
        assert LinearIssueLabelPayload.model_validate({**VALID, "issueLabel": None}).issue_label is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issueLabel", "text", SELinearIssueLabelPayloadInvalidIssueLabel),
            ("issueLabel", 3, SELinearIssueLabelPayloadInvalidIssueLabel),
            ("issueLabel", True, SELinearIssueLabelPayloadInvalidIssueLabel),
            ("issueLabel", [], SELinearIssueLabelPayloadInvalidIssueLabel),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueLabelPayload.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueLabelPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueLabelPayloadException, ValidationError)):
            LinearIssueLabelPayload.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        payload = LinearIssueLabelPayload.model_validate(VALID)
        assert set(payload.model_dump()) == {"success", "issueLabel"}
        assert LinearIssueLabelPayload.model_validate(payload.model_dump()) == payload
        assert LinearIssueLabelPayload.model_validate_json(payload.model_dump_json()) == payload

    def test_the_model_is_frozen(self) -> None:
        payload = LinearIssueLabelPayload.model_validate(VALID)
        with pytest.raises(ValidationError):
            payload.issue_label = None
