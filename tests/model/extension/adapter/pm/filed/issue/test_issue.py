from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import FiledIssueKind
from hscaffold.model.extension.adapter.pm.filed.issue.exception import (
    SEFiledIssueInvalidFingerprint,
    SEFiledIssueInvalidKind,
    SEFiledIssueInvalidToolId,
    SEFiledIssueInvalidUrl,
    SEInvalidFiledIssueException,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue

VALID = {"tool-id": "github#12", "url": "https://example.com/12", "fingerprint": "abc123", "kind": "bug"}
REQUIRED = ("tool-id", "fingerprint", "kind")


class TestFiledIssue:
    def test_defaults(self) -> None:
        issue = FiledIssue(tool_id="github#12", fingerprint="abc123", kind=FiledIssueKind.BUG)
        assert issue.url is None
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                FiledIssue.model_validate(data)

    def test_full_valid_construction(self) -> None:
        issue = FiledIssue(tool_id=" a ", url=" https://x.io ", fingerprint=" f ", kind=FiledIssueKind.USABILITY)
        assert issue.tool_id == "a"
        assert issue.url == "https://x.io"
        assert issue.fingerprint == "f"
        assert issue.kind is FiledIssueKind.USABILITY

    @pytest.mark.parametrize("kind", list(FiledIssueKind))
    def test_kind_accepts_each_filed_issue_kind(self, kind: FiledIssueKind) -> None:
        assert FiledIssue.model_validate({**VALID, "kind": kind}).kind is kind
        assert FiledIssue.model_validate({**VALID, "kind": kind.value}).kind is kind

    def test_none_becomes_the_default(self) -> None:
        assert FiledIssue.model_validate({**VALID, "url": None}).url is None
        for field in REQUIRED:
            with pytest.raises((SEInvalidFiledIssueException, ValidationError)):
                FiledIssue.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tool-id", "", SEFiledIssueInvalidToolId),
            ("tool-id", "   ", SEFiledIssueInvalidToolId),
            ("tool-id", 3, SEFiledIssueInvalidToolId),
            ("url", "", SEFiledIssueInvalidUrl),
            ("url", "   ", SEFiledIssueInvalidUrl),
            ("url", 3, SEFiledIssueInvalidUrl),
            ("fingerprint", "", SEFiledIssueInvalidFingerprint),
            ("fingerprint", "   ", SEFiledIssueInvalidFingerprint),
            ("fingerprint", 3, SEFiledIssueInvalidFingerprint),
            ("kind", "telepathy", SEFiledIssueInvalidKind),
            ("kind", 3, SEFiledIssueInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            FiledIssue.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidFiledIssueException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidFiledIssueException, ValidationError)):
            FiledIssue.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        issue = FiledIssue.model_validate(VALID)
        assert issue.model_dump() == {**VALID, "kind": FiledIssueKind.BUG}
        assert FiledIssue.model_validate(issue.model_dump()) == issue
        assert FiledIssue.model_validate_json(issue.model_dump_json()) == issue

    def test_the_model_is_frozen(self) -> None:
        issue = FiledIssue.model_validate(VALID)
        with pytest.raises(ValidationError):
            issue.url = "x"
