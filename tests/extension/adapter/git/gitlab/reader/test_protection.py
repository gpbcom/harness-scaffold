from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.reader.protection.protection import ProtectedBranchReader
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection

PROTECTED: Dict[str, JsonValue] = {"id": 1, "name": "main", "allow_force_push": False}
PROJECT: Dict[str, JsonValue] = {"id": 5, "only_allow_merge_if_pipeline_succeeds": True}
RULES: List[JsonValue] = [{"id": 1, "name": "any", "approvals_required": 1, "protected_branches": []}]
PUSH_RULE: Dict[str, JsonValue] = {"id": 3, "reject_unsigned_commits": True}

CHECKS_REQUIRED = "required_checks: GitLab names no required checks; the whole pipeline must succeed to merge."
CHECKS_OPTIONAL = "required_checks: GitLab names no required checks, and no pipeline is required to merge."
NO_RULES = "required_approvals: GitLab gave no approval rules for this project."
NO_PUSH_RULE = "signed_commits: GitLab gave no push rule for this project."


def read(
    protected: Optional[Dict[str, JsonValue]] = PROTECTED,
    project: Dict[str, JsonValue] = PROJECT,
    rules: Optional[List[JsonValue]] = RULES,
    push_rule: Optional[Dict[str, JsonValue]] = PUSH_RULE,
    branch: str = "main",
) -> BranchProtection:
    return ProtectedBranchReader().to_protection(branch, protected, project, rules, push_rule)


class TestProtectedBranchReader:
    def test_a_fully_described_branch_has_no_note_but_the_pipeline_one(self) -> None:
        protection = read()
        assert protection.branch == "main"
        assert protection.required_checks == []
        assert protection.required_approvals == 1
        assert protection.force_push_allowed is False
        assert protection.signed_commits is True
        assert protection.notes == [CHECKS_REQUIRED]

    def test_an_unprotected_branch_allows_force_push_and_says_so(self) -> None:
        protection = read(protected=None, branch="dev")
        assert protection.force_push_allowed is True
        assert protection.notes[0] == "branch: dev is not protected on GitLab."

    @pytest.mark.parametrize(("flag", "expected"), [(True, True), (False, False), (None, False)])
    def test_allow_force_push_gives_force_push_allowed(self, flag: Optional[bool], expected: bool) -> None:
        protected: Dict[str, JsonValue] = {"name": "main", "allow_force_push": flag}
        assert read(protected=protected).force_push_allowed is expected

    def test_a_protected_branch_without_the_field_forbids_force_push(self) -> None:
        assert read(protected={"name": "main"}).force_push_allowed is False

    @pytest.mark.parametrize(
        ("flag", "note"),
        [(True, CHECKS_REQUIRED), (False, CHECKS_OPTIONAL), (None, CHECKS_OPTIONAL)],
    )
    def test_the_required_checks_note_follows_the_pipeline_setting(self, flag: Optional[bool], note: str) -> None:
        protection = read(project={"id": 5, "only_allow_merge_if_pipeline_succeeds": flag})
        assert protection.required_checks == []
        assert protection.notes == [note]

    def test_a_project_without_the_setting_needs_no_pipeline(self) -> None:
        assert read(project={"id": 5}).notes == [CHECKS_OPTIONAL]

    def test_the_highest_rule_for_all_branches_wins(self) -> None:
        rules: List[JsonValue] = [
            {"approvals_required": 1, "protected_branches": []},
            {"approvals_required": 3, "protected_branches": []},
            {"approvals_required": 2, "protected_branches": []},
        ]
        assert read(rules=rules).required_approvals == 3

    def test_a_rule_for_the_named_branch_applies(self) -> None:
        rules: List[JsonValue] = [
            {"approvals_required": 1, "protected_branches": []},
            {"approvals_required": 4, "protected_branches": [{"id": 9, "name": "main"}]},
        ]
        assert read(rules=rules).required_approvals == 4

    def test_a_rule_for_another_branch_does_not_apply(self) -> None:
        rules: List[JsonValue] = [
            {"approvals_required": 5, "protected_branches": [{"id": 9, "name": "release"}]},
            {"approvals_required": 2, "protected_branches": []},
        ]
        assert read(rules=rules).required_approvals == 2

    def test_no_rule_applying_gives_zero(self) -> None:
        rules: List[JsonValue] = [{"approvals_required": 5, "protected_branches": [{"id": 9, "name": "release"}]}]
        protection = read(rules=rules)
        assert protection.required_approvals == 0
        assert protection.notes == [CHECKS_REQUIRED]

    def test_an_empty_list_of_rules_gives_zero_and_no_note(self) -> None:
        protection = read(rules=[])
        assert protection.required_approvals == 0
        assert NO_RULES not in protection.notes

    def test_missing_approval_rules_give_zero_and_a_note(self) -> None:
        protection = read(rules=None)
        assert protection.required_approvals == 0
        assert protection.notes == [CHECKS_REQUIRED, NO_RULES]

    def test_missing_push_rule_gives_false_and_a_note(self) -> None:
        protection = read(push_rule=None)
        assert protection.signed_commits is False
        assert protection.notes == [CHECKS_REQUIRED, NO_PUSH_RULE]

    def test_an_empty_push_rule_gives_false_and_no_note(self) -> None:
        protection = read(push_rule={})
        assert protection.signed_commits is False
        assert protection.notes == [CHECKS_REQUIRED]

    @pytest.mark.parametrize(("flag", "expected"), [(True, True), (False, False), (None, False)])
    def test_reject_unsigned_commits_gives_signed_commits(self, flag: Optional[bool], expected: bool) -> None:
        assert read(push_rule={"reject_unsigned_commits": flag}).signed_commits is expected

    def test_notes_keep_their_order_and_start_with_their_field(self) -> None:
        protection = read(protected=None, project={"id": 5}, rules=None, push_rule=None, branch="dev")
        assert [note.split(":")[0] for note in protection.notes] == [
            "branch",
            "required_checks",
            "required_approvals",
            "signed_commits",
        ]

    def test_every_note_is_logged_at_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("WARNING"):
            protection = read(protected=None, rules=None, push_rule=None)
        warned = [record.getMessage() for record in caplog.records if record.levelname == "WARNING"]
        assert warned == protection.notes
