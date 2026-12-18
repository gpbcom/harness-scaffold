from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation, BranchReason, BranchVerdictKind
from hscaffold.model.module.board.branch.verdict.exception import (
    SEBranchVerdictActionMismatch,
    SEBranchVerdictInvalidAction,
    SEBranchVerdictInvalidBase,
    SEBranchVerdictInvalidBranch,
    SEBranchVerdictInvalidLocation,
    SEBranchVerdictInvalidReason,
    SEBranchVerdictInvalidTicket,
    SEBranchVerdictInvalidVerdict,
    SEBranchVerdictInvalidWorktree,
    SEInvalidBranchVerdictException,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict


def a_data() -> Dict[str, JsonValue]:
    return {
        "branch": "feature/billing",
        "location": "both",
        "verdict": "keep",
        "reason": "open",
        "base": "develop",
        "action": "none",
    }


class TestBranchVerdict:
    def test_defaults(self) -> None:
        verdict = BranchVerdict.model_validate(a_data())

        assert verdict.branch == "feature/billing"
        assert verdict.location == BranchLocation.BOTH
        assert verdict.verdict == BranchVerdictKind.KEEP
        assert verdict.reason == BranchReason.OPEN
        assert verdict.base == "develop"
        assert verdict.worktree is None
        assert verdict.ticket is None
        assert verdict.action == BranchAction.NONE

    def test_full_valid_construction(self) -> None:
        verdict = BranchVerdict.model_validate(
            {
                "branch": " feature/T6.03 ",
                "location": "local",
                "verdict": "merged",
                "reason": "integrated",
                "base": " develop ",
                "worktree": "../repo-tickets/T6.03",
                "ticket": " T6.03 ",
                "action": "delete",
            }
        )

        assert verdict.branch == "feature/T6.03"
        assert verdict.location == BranchLocation.LOCAL
        assert verdict.verdict == BranchVerdictKind.MERGED
        assert verdict.reason == BranchReason.INTEGRATED
        assert verdict.base == "develop"
        assert verdict.worktree == Path("../repo-tickets/T6.03")
        assert verdict.ticket == "T6.03"
        assert verdict.action == BranchAction.DELETE

    def test_none_becomes_the_default(self) -> None:
        data = a_data()
        data["worktree"] = None
        data["ticket"] = None

        verdict = BranchVerdict.model_validate(data)

        assert verdict.worktree is None
        assert verdict.ticket is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("branch", None, SEBranchVerdictInvalidBranch),
            ("branch", 5, SEBranchVerdictInvalidBranch),
            ("branch", True, SEBranchVerdictInvalidBranch),
            ("branch", "", SEBranchVerdictInvalidBranch),
            ("branch", "   ", SEBranchVerdictInvalidBranch),
            ("branch", "feature/a b", SEBranchVerdictInvalidBranch),
            ("branch", "feature/a..b", SEBranchVerdictInvalidBranch),
            ("branch", "feature/a.lock", SEBranchVerdictInvalidBranch),
            ("location", None, SEBranchVerdictInvalidLocation),
            ("location", "nowhere", SEBranchVerdictInvalidLocation),
            ("location", 5, SEBranchVerdictInvalidLocation),
            ("location", True, SEBranchVerdictInvalidLocation),
            ("verdict", None, SEBranchVerdictInvalidVerdict),
            ("verdict", "nope", SEBranchVerdictInvalidVerdict),
            ("verdict", 5, SEBranchVerdictInvalidVerdict),
            ("verdict", True, SEBranchVerdictInvalidVerdict),
            ("reason", None, SEBranchVerdictInvalidReason),
            ("reason", "own commits", SEBranchVerdictInvalidReason),
            ("reason", 5, SEBranchVerdictInvalidReason),
            ("reason", True, SEBranchVerdictInvalidReason),
            ("base", None, SEBranchVerdictInvalidBase),
            ("base", "", SEBranchVerdictInvalidBase),
            ("base", "   ", SEBranchVerdictInvalidBase),
            ("base", 5, SEBranchVerdictInvalidBase),
            ("base", True, SEBranchVerdictInvalidBase),
            ("worktree", 5, SEBranchVerdictInvalidWorktree),
            ("worktree", True, SEBranchVerdictInvalidWorktree),
            ("worktree", "", SEBranchVerdictInvalidWorktree),
            ("worktree", "   ", SEBranchVerdictInvalidWorktree),
            ("ticket", 5, SEBranchVerdictInvalidTicket),
            ("ticket", True, SEBranchVerdictInvalidTicket),
            ("ticket", "", SEBranchVerdictInvalidTicket),
            ("ticket", "T6", SEBranchVerdictInvalidTicket),
            ("ticket", "6.05", SEBranchVerdictInvalidTicket),
            ("ticket", "t6.05", SEBranchVerdictInvalidTicket),
            ("action", None, SEBranchVerdictInvalidAction),
            ("action", "remove", SEBranchVerdictInvalidAction),
            ("action", 5, SEBranchVerdictInvalidAction),
            ("action", True, SEBranchVerdictInvalidAction),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            BranchVerdict.model_validate(data)

    @pytest.mark.parametrize("field", ["branch", "location", "verdict", "reason", "base", "action"])
    def test_a_required_field_is_refused_when_missing(self, field: str) -> None:
        data = a_data()
        del data[field]

        with pytest.raises(SEInvalidBranchVerdictException):
            BranchVerdict.model_validate(data)

    @pytest.mark.parametrize(
        ("verdict", "action"),
        [
            ("keep", "none"),
            ("merged", "delete"),
            ("abandoned", "delete"),
            ("live", "rebase"),
            ("live", "none"),
        ],
    )
    def test_an_allowed_action_is_accepted(self, verdict: str, action: str) -> None:
        data = a_data()
        data["verdict"] = verdict
        data["action"] = action

        built = BranchVerdict.model_validate(data)

        assert built.verdict == BranchVerdictKind(verdict)
        assert built.action == BranchAction(action)

    @pytest.mark.parametrize(
        ("verdict", "action"),
        [
            ("keep", "delete"),
            ("keep", "rebase"),
            ("merged", "none"),
            ("merged", "rebase"),
            ("abandoned", "none"),
            ("abandoned", "rebase"),
            ("live", "delete"),
        ],
    )
    def test_a_forbidden_action_is_refused(self, verdict: str, action: str) -> None:
        data = a_data()
        data["verdict"] = verdict
        data["action"] = action

        with pytest.raises(SEBranchVerdictActionMismatch):
            BranchVerdict.model_validate(data)

    @pytest.mark.parametrize("name", ["feature/billing", "feature/été", "develop", "release/1.2.0", "a.b/c-d_e"])
    def test_a_name_with_allowed_characters_is_accepted(self, name: str) -> None:
        assert BranchVerdict.accepts(name) is True

    @pytest.mark.parametrize(
        "name",
        [
            "",
            "feature billing",
            "feature/a b",
            "feature..billing",
            "feature~1",
            "feature^",
            "feature:x",
            "feature?",
            "feature*",
            "feature[1]",
            "feature\\x",
            "-feature",
            "/feature",
            "feature/",
            "feature.",
            "feature.lock",
            "feature/x.lock",
            "feature\x00",
            "feature\tx",
            "feature\nx",
            "feature\x7f",
        ],
    )
    def test_a_name_with_a_forbidden_character_is_refused(self, name: str) -> None:
        assert BranchVerdict.accepts(name) is False

    def test_rejects_unknown_keys(self) -> None:
        data = a_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            BranchVerdict.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        verdict = BranchVerdict.model_validate(a_data())

        with pytest.raises(ValidationError):
            verdict.base = "main"

    @pytest.mark.parametrize(
        "exception",
        [
            SEBranchVerdictActionMismatch,
            SEBranchVerdictInvalidAction,
            SEBranchVerdictInvalidBase,
            SEBranchVerdictInvalidBranch,
            SEBranchVerdictInvalidLocation,
            SEBranchVerdictInvalidReason,
            SEBranchVerdictInvalidTicket,
            SEBranchVerdictInvalidVerdict,
            SEBranchVerdictInvalidWorktree,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidBranchVerdictException)
        assert issubclass(SEInvalidBranchVerdictException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        verdict = BranchVerdict(
            branch="feature/T6.03",
            location=BranchLocation.REMOTE,
            verdict=BranchVerdictKind.LIVE,
            reason=BranchReason.OWN_COMMITS,
            base="develop",
            worktree=Path("../repo-tickets/T6.03"),
            ticket="T6.03",
            action=BranchAction.REBASE,
        )

        assert BranchVerdict.model_validate(verdict.model_dump()) == verdict
        assert BranchVerdict.model_validate_json(verdict.model_dump_json()) == verdict
