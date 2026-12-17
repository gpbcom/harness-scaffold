from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.protection.exception import (
    SEBranchProtectionInvalidBranch,
    SEBranchProtectionInvalidForcePushAllowed,
    SEBranchProtectionInvalidNotes,
    SEBranchProtectionInvalidRequiredApprovals,
    SEBranchProtectionInvalidRequiredChecks,
    SEBranchProtectionInvalidSignedCommits,
)
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection


class TestBranchProtection:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"branch": "develop"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        protection = BranchProtection.model_validate(values)
        assert protection.branch == "develop"
        assert protection.required_checks == []
        assert protection.required_approvals == 0
        assert protection.force_push_allowed is False
        assert protection.signed_commits is False
        assert protection.notes == []

    def test_full_valid_construction(self) -> None:
        protection = BranchProtection.model_validate(
            {
                "branch": " master ",
                "required_checks": [" ci ", "lint"],
                "required_approvals": 2,
                "force_push_allowed": True,
                "signed_commits": True,
                "notes": [" not readable "],
            }
        )
        assert protection.branch == "master"
        assert protection.required_checks == ["ci", "lint"]
        assert protection.required_approvals == 2
        assert protection.force_push_allowed is True
        assert protection.signed_commits is True
        assert protection.notes == ["not readable"]

    def test_the_minimum_of_required_approvals_is_zero(self) -> None:
        assert BranchProtection.REQUIRED_APPROVALS_MIN == 0

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("required_checks", []),
            ("required_approvals", 0),
            ("force_push_allowed", False),
            ("signed_commits", False),
            ("notes", []),
        ],
    )
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str, default: JsonValue) -> None:
        values[field] = None
        protection = BranchProtection.model_validate(values)
        assert getattr(protection, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("branch", None, SEBranchProtectionInvalidBranch),
            ("branch", "", SEBranchProtectionInvalidBranch),
            ("branch", "  ", SEBranchProtectionInvalidBranch),
            ("branch", 3, SEBranchProtectionInvalidBranch),
            ("required_checks", [""], SEBranchProtectionInvalidRequiredChecks),
            ("required_checks", ["  "], SEBranchProtectionInvalidRequiredChecks),
            ("required_checks", [3], SEBranchProtectionInvalidRequiredChecks),
            ("required_checks", "ci", SEBranchProtectionInvalidRequiredChecks),
            ("required_approvals", True, SEBranchProtectionInvalidRequiredApprovals),
            ("required_approvals", -1, SEBranchProtectionInvalidRequiredApprovals),
            ("required_approvals", "2", SEBranchProtectionInvalidRequiredApprovals),
            ("force_push_allowed", 1, SEBranchProtectionInvalidForcePushAllowed),
            ("force_push_allowed", "yes", SEBranchProtectionInvalidForcePushAllowed),
            ("signed_commits", 1, SEBranchProtectionInvalidSignedCommits),
            ("signed_commits", "yes", SEBranchProtectionInvalidSignedCommits),
            ("notes", [""], SEBranchProtectionInvalidNotes),
            ("notes", [3], SEBranchProtectionInvalidNotes),
            ("notes", "note", SEBranchProtectionInvalidNotes),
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
            BranchProtection.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            BranchProtection.model_validate(values)

    def test_round_trip(self) -> None:
        protection = BranchProtection.model_validate(
            {
                "branch": "develop",
                "required_checks": ["ci"],
                "required_approvals": 1,
                "force_push_allowed": True,
                "signed_commits": True,
                "notes": ["a note"],
            }
        )
        assert BranchProtection.model_validate(protection.model_dump(mode="json")) == protection

    def test_a_missing_branch_is_refused(self) -> None:
        with pytest.raises((ValidationError, SEBranchProtectionInvalidBranch)):
            BranchProtection.model_validate({})

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        protection = BranchProtection.model_validate(values)
        with pytest.raises(ValidationError):
            protection.branch = "other"
