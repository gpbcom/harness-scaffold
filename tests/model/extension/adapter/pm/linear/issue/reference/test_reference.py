from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.issue.reference.exception import (
    SEInvalidLinearIssueReferenceException,
    SELinearIssueReferenceInvalidId,
    SELinearIssueReferenceInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.linear.issue.reference.reference import LinearIssueReference

VALID = {"id": "issue-1", "title": "Add the login page"}
REQUIRED = ("id", "title")


class TestLinearIssueReference:
    def test_defaults(self) -> None:
        assert LinearIssueReference(id="issue-1", title="Add the login page") == LinearIssueReference.model_validate(
            VALID
        )
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                LinearIssueReference.model_validate(data)

    def test_full_valid_construction(self) -> None:
        item = LinearIssueReference(id=" issue-2 ", title=" Fix the form ")
        assert item.id == "issue-2"
        assert item.title == "Fix the form"

    def test_none_becomes_the_default(self) -> None:
        for field in REQUIRED:
            with pytest.raises((SEInvalidLinearIssueReferenceException, ValidationError)):
                LinearIssueReference.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SELinearIssueReferenceInvalidId),
            ("id", "   ", SELinearIssueReferenceInvalidId),
            ("id", 3, SELinearIssueReferenceInvalidId),
            ("id", True, SELinearIssueReferenceInvalidId),
            ("id", None, SELinearIssueReferenceInvalidId),
            ("title", "", SELinearIssueReferenceInvalidTitle),
            ("title", "   ", SELinearIssueReferenceInvalidTitle),
            ("title", 3, SELinearIssueReferenceInvalidTitle),
            ("title", True, SELinearIssueReferenceInvalidTitle),
            ("title", None, SELinearIssueReferenceInvalidTitle),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueReference.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueReferenceException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueReferenceException, ValidationError)):
            LinearIssueReference.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        item = LinearIssueReference.model_validate(VALID)
        assert set(item.model_dump()) == {"id", "title"}
        assert item.model_dump() == VALID
        assert LinearIssueReference.model_validate(item.model_dump()) == item
        assert LinearIssueReference.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = LinearIssueReference.model_validate(VALID)
        with pytest.raises(ValidationError):
            item.id = "x"
