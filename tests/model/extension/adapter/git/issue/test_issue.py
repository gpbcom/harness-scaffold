from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.issue.exception import SEGitIssueInvalidAddress, SEGitIssueInvalidNumber
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue


class TestGitIssue:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"number": 4, "address": "https://example.test/acme/repo/issues/4"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        issue = GitIssue.model_validate(values)
        assert issue.number == 4
        assert GitIssue.NUMBER_MIN == 1

    def test_full_valid_construction(self) -> None:
        issue = GitIssue.model_validate({"number": 1, "address": "  https://example.test/i/1 "})
        assert issue.number == 1
        assert issue.address == "https://example.test/i/1"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("number", SEGitIssueInvalidNumber), ("address", SEGitIssueInvalidAddress)],
    )
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str, exception: type) -> None:
        values[field] = None
        with pytest.raises(exception):
            GitIssue.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", True, SEGitIssueInvalidNumber),
            ("number", 0, SEGitIssueInvalidNumber),
            ("number", -1, SEGitIssueInvalidNumber),
            ("number", "4", SEGitIssueInvalidNumber),
            ("number", None, SEGitIssueInvalidNumber),
            ("address", "", SEGitIssueInvalidAddress),
            ("address", "   ", SEGitIssueInvalidAddress),
            ("address", 3, SEGitIssueInvalidAddress),
            ("address", None, SEGitIssueInvalidAddress),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            GitIssue.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            GitIssue.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        issue = GitIssue.model_validate(values)
        assert GitIssue.model_validate(issue.model_dump(mode="json")) == issue

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        issue = GitIssue.model_validate(values)
        with pytest.raises(ValidationError):
            issue.number = 5
